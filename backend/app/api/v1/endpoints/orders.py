import hashlib
import hmac

import httpx
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.v1.deps import get_current_user
from app.core.config import get_settings
from app.models import User

router = APIRouter(prefix="/orders", tags=["orders"])

RAZORPAY_BASE = "https://api.razorpay.com/v1"


class CreateOrderRequest(BaseModel):
    amount: float  # INR


class VerifyRequest(BaseModel):
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


@router.post("/create")
async def create_order(
    payload: CreateOrderRequest,
    current: User = Depends(get_current_user),
) -> dict:
    settings = get_settings()
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            f"{RAZORPAY_BASE}/orders",
            auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET),
            json={
                "amount": int(payload.amount * 100),
                "currency": "INR",
                "receipt": f"mk_{str(current.user_id)[:8]}",
            },
        )
    if resp.status_code != 200:
        raise HTTPException(502, f"Razorpay error: {resp.text}")
    order = resp.json()
    return {
        "order_id": order["id"],
        "amount": order["amount"],
        "currency": order["currency"],
        "key_id": settings.RAZORPAY_KEY_ID,
    }


@router.post("/verify")
async def verify_payment(
    payload: VerifyRequest,
    current: User = Depends(get_current_user),
) -> dict:
    settings = get_settings()
    body = f"{payload.razorpay_order_id}|{payload.razorpay_payment_id}"
    expected = hmac.new(
        settings.RAZORPAY_KEY_SECRET.encode(),
        body.encode(),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(expected, payload.razorpay_signature):
        raise HTTPException(400, "Payment verification failed")
    return {"status": "success", "payment_id": payload.razorpay_payment_id}
