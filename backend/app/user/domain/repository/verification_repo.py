from abc import ABCMeta, abstractmethod

# 시간과 횟수 규칙 (API.md §14)
CODE_TTL_SECONDS = 300  # 코드 유효 시간
RESEND_COOLDOWN_SECONDS = 60  # 재발송 대기
VERIFIED_TTL_SECONDS = 1800  # 인증 후 가입을 끝내야 하는 시간
MAX_ATTEMPTS = 5  # 이 횟수만큼 틀리면 코드를 버린다


class IVerificationRepository(metaclass=ABCMeta):
    """이메일 인증 상태 저장소. email은 소문자로 정규화한 값을 받는다"""

    @abstractmethod
    def start_cooldown(self, email: str) -> bool:
        """재발송 대기 중이면 False, 아니면 대기를 시작하고 True"""
        raise NotImplementedError

    @abstractmethod
    def clear_cooldown(self, email: str):
        """메일 발송에 실패했을 때 바로 다시 요청할 수 있게 한다"""
        raise NotImplementedError

    @abstractmethod
    def save_code(self, email: str, code_hash: str):
        """이전 코드와 시도 횟수를 버리고 새 코드를 저장한다"""
        raise NotImplementedError

    @abstractmethod
    def find_code_hash(self, email: str) -> str | None:
        """코드가 없거나 만료됐으면 None"""
        raise NotImplementedError

    @abstractmethod
    def add_attempt(self, email: str) -> int:
        """시도 횟수를 1 올리고 누적 값을 돌려준다. 코드가 없으면 0"""
        raise NotImplementedError

    @abstractmethod
    def delete_code(self, email: str):
        raise NotImplementedError

    @abstractmethod
    def mark_verified(self, email: str):
        raise NotImplementedError

    @abstractmethod
    def is_verified(self, email: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def delete_verified(self, email: str):
        """가입에 성공하면 인증 기록을 지운다"""
        raise NotImplementedError
