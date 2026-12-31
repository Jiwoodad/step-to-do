import hashlib
import hmac
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from fastapi import HTTPException, status

from app.user.domain.repository.user_repo import IUserRepository
from app.user.domain.repository.verification_repo import (
    CODE_TTL_SECONDS,
    MAX_ATTEMPTS,
    RESEND_COOLDOWN_SECONDS,
    VERIFIED_TTL_SECONDS,
    IVerificationRepository,
)
from common.auth import generate_verification_code
from config import get_settings

settings = get_settings()


def _hash_code(code: str) -> str:
    # 6자리는 경우의 수가 적어 비밀키를 섞어 해시한다
    key = settings.verification_secret.encode()
    return hmac.new(key, code.encode(), hashlib.sha256).hexdigest()


class EmailService:
    def __init__(
        self,
        verification_repo: IVerificationRepository,
        user_repo: IUserRepository,
    ):
        self.verification_repo = verification_repo
        self.user_repo = user_repo

    def _reject_too_many_attempts(self, email: str):
        self.verification_repo.delete_code(email)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="시도 횟수를 넘었습니다. 인증코드를 다시 요청해 주세요.",
        )

    def _is_registered(self, email: str) -> bool:
        try:
            self.user_repo.find_by_email(email)
        except HTTPException as e:
            # find_by_email은 사용자가 없으면 422를 던진다
            if e.status_code != 422:
                raise
            return False
        return True

    def _send_email(self, receiver_email: str, code: str):
        message = MIMEMultipart()
        message["From"] = settings.smtp_email
        message["To"] = receiver_email
        message["Subject"] = "[StepToDo] 이메일 인증 코드입니다"
        message.attach(MIMEText(f"6자리 인증번호는 {code}입니다.", "plain"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
            server.login(settings.smtp_email, settings.smtp_password)
            server.send_message(message)

    def send_verification_code(self, email: str) -> dict:
        email = email.strip().lower()

        if self._is_registered(email):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="이미 가입된 이메일입니다.",
            )

        if not self.verification_repo.start_cooldown(email):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="인증코드를 방금 보냈습니다. 잠시 후 다시 요청해 주세요.",
            )

        code = generate_verification_code()
        self.verification_repo.save_code(email, _hash_code(code))

        try:
            self._send_email(email, code)
        except (smtplib.SMTPException, OSError):
            # 발송에 실패하면 바로 다시 요청할 수 있게 한다
            self.verification_repo.delete_code(email)
            self.verification_repo.clear_cooldown(email)
            raise

        return {
            "expires_in": CODE_TTL_SECONDS,
            "resend_after": RESEND_COOLDOWN_SECONDS,
        }

    def verify_code(self, email: str, code: str) -> dict:
        email = email.strip().lower()

        # 비교하기 전에 횟수부터 올린다. 요청이 동시에 와도 비교는 MAX_ATTEMPTS번까지만 된다
        attempts = self.verification_repo.add_attempt(email)
        if attempts > MAX_ATTEMPTS:
            self._reject_too_many_attempts(email)

        code_hash = self.verification_repo.find_code_hash(email)
        if code_hash and hmac.compare_digest(code_hash, _hash_code(code)):
            self.verification_repo.mark_verified(email)
            self.verification_repo.delete_code(email)
            return {"verified": True, "expires_in": VERIFIED_TTL_SECONDS}

        if attempts >= MAX_ATTEMPTS:
            self._reject_too_many_attempts(email)

        # 틀린 코드와 만료된 코드는 같은 응답을 준다
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="인증코드가 올바르지 않습니다.",
        )
