from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user
from app.db.session import get_db
from app.models import Subscription, SubscriptionPlanType, SubscriptionStatus, User

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])

PLANS = {
    "weekly": {
        "plan_type": "weekly",
        "name": "Weekly Meal Plan",
        "duration_days": 7,
        "meals_per_week": 5,
        "price": 1499.00,
        "description": "7 days of curated recipes, fresh ingredient bundles delivered twice a week.",
        "features": [
            "5 chef-curated recipes per week",
            "Pre-portioned ingredient bundles",
            "2 deliveries per week",
            "Dietary preference matching",
            "Cancel anytime",
        ],
    },
    "monthly": {
        "plan_type": "monthly",
        "name": "Monthly Meal Plan",
        "duration_days": 30,
        "meals_per_week": 5,
        "price": 4999.00,
        "description": "30 days of diverse recipes covering all major Indian cuisines. Best value.",
        "features": [
            "20+ chef-curated recipes per month",
            "Pre-portioned ingredient bundles",
            "Weekly deliveries",
            "Priority customer support",
            "10% discount on bundles",
            "Free delivery",
        ],
    },
}


class SubscribeRequest(BaseModel):
    plan_type: str
    razorpay_payment_id: str | None = None


class SubscriptionOut(BaseModel):
    subscription_id: str
    plan_type: str
    status: str
    started_at: str | None


@router.get("/plans")
async def list_plans() -> list[dict]:
    return list(PLANS.values())


@router.post("/subscribe", response_model=SubscriptionOut)
async def subscribe(
    payload: SubscribeRequest,
    current: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> SubscriptionOut:
    plan = PLANS.get(payload.plan_type)
    if not plan:
        from fastapi import HTTPException
        raise HTTPException(400, "Invalid plan_type")

    try:
        plan_enum = SubscriptionPlanType(payload.plan_type)
    except ValueError:
        from fastapi import HTTPException
        raise HTTPException(400, "Invalid plan_type")

    sub = Subscription(
        user_id=current.user_id,
        plan_type=plan_enum,
        status=SubscriptionStatus.active,
        started_at=datetime.now(timezone.utc),
        razorpay_subscription_id=payload.razorpay_payment_id,
    )
    db.add(sub)
    await db.commit()
    await db.refresh(sub)

    return SubscriptionOut(
        subscription_id=str(sub.subscription_id),
        plan_type=sub.plan_type.value,
        status=sub.status.value,
        started_at=sub.started_at.isoformat() if sub.started_at else None,
    )


@router.get("/my", response_model=list[SubscriptionOut])
async def my_subscriptions(
    current: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[SubscriptionOut]:
    rows = (
        await db.execute(
            select(Subscription)
            .where(Subscription.user_id == current.user_id)
            .order_by(Subscription.created_at.desc())
        )
    ).scalars().all()

    return [
        SubscriptionOut(
            subscription_id=str(s.subscription_id),
            plan_type=s.plan_type.value,
            status=s.status.value,
            started_at=s.started_at.isoformat() if s.started_at else None,
        )
        for s in rows
    ]
