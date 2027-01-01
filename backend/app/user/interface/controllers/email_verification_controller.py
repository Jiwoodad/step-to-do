from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import AfterValidator, BaseModel, EmailStr, StringConstraints
from dependency_injector.wiring import inject, Provide

from app.user.services.email_service import EmailService
from containers import Container

router = APIRouter(prefix="/api/auth/email-verification")


# 가입 요청과 같은 규칙. 소문자로 바꿔 저장·비교한다 (API.md §2.6)
Email = Annotated[EmailStr, AfterValidator(str.lower)]


class SendCodeBody(BaseModel):
    email: Email


class SendCodeResponse(BaseModel):
    expires_in: int
    resend_after: int


class VerifyCodeBody(BaseModel):
    email: Email
    code: Annotated[str, StringConstraints(pattern=r"^[0-9]{6}$")]


class VerifyCodeResponse(BaseModel):
    verified: bool
    expires_in: int


@router.post("/send", response_model=SendCodeResponse)
@inject
def send_code(
    body: SendCodeBody,
    email_service: EmailService = Depends(Provide[Container.email_service]),
):
    return email_service.send_verification_code(body.email)


@router.post("/verify", response_model=VerifyCodeResponse)
@inject
def verify_code(
    body: VerifyCodeBody,
    email_service: EmailService = Depends(Provide[Container.email_service]),
):
    return email_service.verify_code(body.email, body.code)
