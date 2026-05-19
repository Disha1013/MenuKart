"""OTP send/verify using Redis with TTL.

Dev mode: OTPs are also logged to stdout so you can use them without an SMS gateway.
"""
import logging
import secrets

import redis.asyncio as aioredis

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

_redis: aioredis.Redis | None = None


def _client() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis


def _key(phone: str) -> str:
    return f"otp:{phone}"


async def issue_otp(phone: str) -> str:
    code = "".join(secrets.choice("0123456789") for _ in range(settings.OTP_LENGTH))
    await _client().set(_key(phone), code, ex=settings.OTP_EXPIRY_SECONDS)
    logger.warning("[DEV] OTP for %s = %s (expires in %ss)", phone, code, settings.OTP_EXPIRY_SECONDS)
    return code


async def verify_otp(phone: str, code: str) -> bool:
    stored = await _client().get(_key(phone))
    if stored is None or stored != code:
        return False
    await _client().delete(_key(phone))
    return True
