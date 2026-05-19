from uuid import UUID

from pydantic import EmailStr, Field

from app.schemas.common import ORMModel


class SignupRequest(ORMModel):
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str | None = Field(default=None, max_length=20)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(ORMModel):
    email: EmailStr
    password: str


class TokenResponse(ORMModel):
    access_token: str
    token_type: str = "bearer"
    user_id: UUID


class OTPSendRequest(ORMModel):
    phone: str = Field(min_length=8, max_length=20)


class OTPVerifyRequest(ORMModel):
    phone: str = Field(min_length=8, max_length=20)
    code: str = Field(min_length=4, max_length=10)


class UserMe(ORMModel):
    user_id: UUID
    name: str
    email: str
    phone: str | None
    role: str
    is_verified: bool
    dietary_prefs: list[str]
    health_conditions: list[str]
