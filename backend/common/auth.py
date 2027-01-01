from dataclasses import dataclass
from fastapi.security import OAuth2PasswordBearer
from typing import Annotated
import secrets

from datetime import datetime, timedelta, timezone
from fastapi import Depends, HTTPException, status
from jose import JWTError, jwt
from enum import Enum

from config import get_settings

settings = get_settings()

SECRET_KEY = settings.jwt_secret


class Role(str, Enum):
    ADMIN = "ADMIN"
    USER = "USER"


def create_access_token(
    payload: dict, role: Role, expired_delta: timedelta = timedelta(minutes=60)
):
    expire = datetime.now(timezone.utc) + expired_delta
    payload.update({"exp": expire, "role": role})
    encoded_jwt = jwt.encode(payload, SECRET_KEY, algorithm="HS256")

    return encoded_jwt


def decode_access_token(token: str):
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            headers={"WWW-Authenticate": "Bearer"},
        )


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/users/login")


@dataclass
class CurrentUser:
    id: int
    role: Role

    def __str__(self):
        return f"{self.id}({self.role})"


# 일반 기능용. 관리자도 일반 사용자와 같은 기능을 쓴다. 관리자 전용 기능은 get_admin_user를 쓴다
def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
    payload = decode_access_token(token)

    user_id = payload.get("sub")
    role = payload.get("role")
    if not user_id or role not in (Role.USER, Role.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            headers={"WWW-Authenticate": "Bearer"},
        )

    return CurrentUser(int(user_id), Role(role))


def get_admin_user(token: Annotated[str, Depends(oauth2_scheme)]):
    payload = decode_access_token(token)

    user_id = payload.get("sub")
    role = payload.get("role")

    if not user_id or not role:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            headers={"WWW-Authenticate": "Bearer"},
        )
    if role != Role.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)

    return CurrentUser(int(user_id), Role(role))


def generate_verification_code():
    code = f"{secrets.randbelow(1_000_000):06d}"
    return code
