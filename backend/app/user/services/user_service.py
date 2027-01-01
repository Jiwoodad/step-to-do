from collections.abc import Callable
from typing import Annotated

from fastapi import HTTPException, status
from app.user.domain.model import User
from app.user.domain.repository.user_repo import IUserRepository
from app.user.domain.repository.verification_repo import IVerificationRepository

from app.utils.crypto import Crypto
from common.auth import create_access_token


class UserService:
    def __init__(
        self,
        hash_password: Callable[[str], str],
        user_repo: IUserRepository,
        crypto: Crypto,
        verification_repo: IVerificationRepository,
    ) -> None:
        self.user_repo = user_repo
        self.hash_password = hash_password
        self.crypto = crypto
        self.verification_repo = verification_repo

    def create_user(self, email: str, password: str, name: str) -> User:
        _user = None
        try:
            _user = self.user_repo.find_by_email(email)
        except HTTPException as e:
            if e.status_code != 422:
                raise e
        if _user:
            raise HTTPException(
                status_code=409,
                detail="이미 가입된 이메일입니다.",
            )

        # 가입 전에 이메일 인증을 끝내야 한다 (API.md §2.2)
        if not self.verification_repo.is_verified(email):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="이메일 인증이 필요합니다.",
            )

        password_hash = self.hash_password(password)
        user = User(email=email, password=password_hash, name=name)
        self.user_repo.save(user)
        self.verification_repo.delete_verified(email)

        return user

    def update_user(
        self, user_id: int, name: str | None = None, password: str | None = None
    ):
        user = self.user_repo.find_by_id(user_id)

        if name:
            user.name = name
        if password:
            user.password = self.hash_password(password)

        self.user_repo.update(user)

        return user

    def get_users(self, page: int, items_per_page: int) -> tuple[int, list[User]]:
        users = self.user_repo.get_users(page, items_per_page)
        return users

    def delete_user(self, user_id: int):
        return self.user_repo.delete(user_id)

    def login(self, email: str, password: str):
        try:
            user = self.user_repo.find_by_email(email.strip().lower())
        except HTTPException as e:
            if e.status_code != 422:
                raise e
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                headers={"WWW-Authenticate": "Bearer"},
                detail="이메일 또는 비밀번호가 올바르지 않습니다.",
            )

        if not self.crypto.verify(password, user.password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                headers={"WWW-Authenticate": "Bearer"},
                detail="이메일 또는 비밀번호가 올바르지 않습니다.",
            )

        # DB에 저장된 역할로 토큰을 만든다. 관리자는 ADMIN 토큰을 받는다
        access_token = create_access_token(
            payload={"sub": str(user.id)}, role=user.role
        )

        return access_token

    def get_me(self, user_id: int) -> User:
        try:
            return self.user_repo.find_by_id(user_id)
        except HTTPException as e:
            if e.status_code != 422:
                raise e
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                headers={"WWW-Authenticate": "Bearer"},
            )
