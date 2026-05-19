from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models import User
from app.schemas.auth import (
    LoginRequest,
    OTPSendRequest,
    OTPVerifyRequest,
    SignupRequest,
    TokenResponse,
    UserMe,
)
from app.services import otp as otp_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(payload: SignupRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    user = User(
        name=payload.name,
        email=payload.email.lower(),
        phone=payload.phone,
        password_hash=hash_password(payload.password),
    )
    db.add(user)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Email or phone already registered")
    await db.refresh(user)
    return TokenResponse(access_token=create_access_token(user.user_id), user_id=user.user_id)


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    user = (
        await db.execute(select(User).where(User.email == payload.email.lower()))
    ).scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account disabled")
    return TokenResponse(access_token=create_access_token(user.user_id), user_id=user.user_id)


@router.post("/otp/send", status_code=status.HTTP_202_ACCEPTED)
async def otp_send(payload: OTPSendRequest) -> dict[str, str]:
    await otp_service.issue_otp(payload.phone)
    return {"status": "sent", "detail": "OTP issued. In dev mode, check server logs for the code."}


@router.post("/otp/verify", response_model=TokenResponse)
async def otp_verify(payload: OTPVerifyRequest, db: AsyncSession = Depends(get_db)) -> TokenResponse:
    ok = await otp_service.verify_otp(payload.phone, payload.code)
    if not ok:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid or expired OTP")

    user = (
        await db.execute(select(User).where(User.phone == payload.phone))
    ).scalar_one_or_none()
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No account for this phone; sign up first")

    if not user.is_verified:
        user.is_verified = True
        await db.commit()
        await db.refresh(user)

    return TokenResponse(access_token=create_access_token(user.user_id), user_id=user.user_id)


@router.get("/me", response_model=UserMe)
async def me(current: User = Depends(get_current_user)) -> UserMe:
    return UserMe(
        user_id=current.user_id,
        name=current.name,
        email=current.email,
        phone=current.phone,
        role=current.role.value,
        is_verified=current.is_verified,
        dietary_prefs=current.dietary_prefs or [],
        health_conditions=current.health_conditions or [],
    )
