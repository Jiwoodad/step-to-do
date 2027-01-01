from typing import Annotated
from datetime import timezone
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import AfterValidator, BaseModel, StringConstraints, EmailStr, Field
from dependency_injector.wiring import inject, Provide
from datetime import datetime

from app.user.infra.repository.user_repo import UserRepository
from app.user.services.user_service import UserService
from app.utils.crypto import Crypto
from containers import Container
from common.auth import CurrentUser, get_current_user, get_admin_user

router = APIRouter(prefix="/api/users")


class CreateUserBody(BaseModel):
    # 형식·254자는 EmailStr이 검사하고 앞뒤 공백도 지운다. 저장·비교는 소문자로 (API.md §2.6)
    email: Annotated[EmailStr, AfterValidator(str.lower)]
    password: str = Field(min_length=8, max_length=64)
    # 앞뒤 공백을 지운 뒤 1~20자 (API.md §2.6). 위반하면 422, loc: ["body", "name"]
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)
    ]


class UpdateUserBody(BaseModel):
    # 보내지 않거나 null이면 바꾸지 않는다. 값을 보내면 가입 때와 같은 규칙으로 검사한다
    name: (
        Annotated[
            str, StringConstraints(strip_whitespace=True, min_length=1, max_length=20)
        ]
        | None
    ) = None
    password: str | None = Field(default=None, min_length=8, max_length=64)


UtcDatetime = Annotated[
    datetime, AfterValidator(lambda v: v.replace(tzinfo=timezone.utc))
]


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    created_at: UtcDatetime


class GetUserResponse(BaseModel):
    total_count: int
    page: int
    users: list[UserResponse]


@router.post("", status_code=201, response_model=UserResponse)
@inject
def create_user(
    user: CreateUserBody,
    user_service: UserService = Depends(Provide[Container.user_service]),
):
    created_user = user_service.create_user(
        email=user.email, password=user.password, name=user.name
    )
    return created_user


@router.put("", response_model=UserResponse)
@inject
def update_user(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    body: UpdateUserBody,
    user_service: UserService = Depends(Provide[Container.user_service]),
):
    user = user_service.update_user(
        user_id=current_user.id,
        name=body.name,
        password=body.password,
    )

    return user


@router.get("", response_model=GetUserResponse, dependencies=[Depends(get_admin_user)])
@inject
def get_users(
    page: int = 1,
    items_per_page: int = 10,
    user_service: UserService = Depends(Provide[Container.user_service]),
):

    total_count, users = user_service.get_users(page, items_per_page)

    # 키 이름은 GetUserResponse의 필드(total_count)와 같아야 한다
    return {"total_count": total_count, "page": page, "users": users}


@router.delete("", status_code=204)
@inject
def delete_user(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    user_service: UserService = Depends(Provide[Container.user_service]),
):
    user_service.delete_user(current_user.id)


@router.post("/login")
@inject
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    user_service: UserService = Depends(Provide[Container.user_service]),
):
    access_token = user_service.login(
        email=form_data.username, password=form_data.password
    )

    return {"access_token": access_token, "token_type": "bearer", "expires_in": 3600}


@router.get("/me", response_model=UserResponse)
@inject
def get_me(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    user_service: UserService = Depends(Provide[Container.user_service]),
):
    return user_service.get_me(current_user.id)
