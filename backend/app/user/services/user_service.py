from collections.abc import Callable
from typing import Annotated

from fastapi import HTTPException, Depends, status
from app.user.domain.model import User
from app.user.domain.repository.user_repo import IUserRepository

from app.utils.crypto import Crypto
from common.auth import create_access_token, Role


class UserService:
    def __init__(
        self,
        hash_password: Callable[[str], str],
        user_repo: IUserRepository,
        crypto: Crypto,
    ) -> None:
        self.user_repo = user_repo
        self.hash_password = hash_password
        self.crypto = crypto

    def create_user(self, email: str, password: str, name: str) -> User:
        _user = None
        try:
            _user = self.user_repo.find_by_email(email)
        except HTTPException as e:
            if e.status_code != 422:
                raise e
        if _user:
            raise HTTPException(status_code=422)

        password_hash = self.hash_password(password)
        user = User(email=email, password=password_hash, name=name)
        self.user_repo.save(user)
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
        user = self.user_repo.find_by_email(email)

        if not self.crypto.verify(password, user.password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

        # DB에 저장된 역할로 토큰을 만든다. 관리자는 ADMIN 토큰을 받는다
        access_token = create_access_token(payload={"user_id": user.id}, role=user.role)

        return access_token
