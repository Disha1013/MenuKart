from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Recipe, RecipeStatus, User, UserRole

router = APIRouter(prefix="/cooks", tags=["cooks"])


class CookOut(BaseModel):
    user_id: str
    name: str
    recipe_count: int
    specialties: list[str]


@router.get("", response_model=list[CookOut])
async def list_cooks(db: AsyncSession = Depends(get_db)) -> list[CookOut]:
    cook_rows = (
        await db.execute(
            select(User).where(
                User.role == UserRole.cook,
                User.is_active.is_(True),
            )
        )
    ).scalars().all()

    result = []
    for cook in cook_rows:
        count_row = (
            await db.execute(
                select(func.count()).select_from(Recipe).where(
                    Recipe.submitted_by_id == cook.user_id,
                    Recipe.status == RecipeStatus.approved,
                    Recipe.is_active.is_(True),
                )
            )
        ).scalar() or 0

        cuisine_rows = (
            await db.execute(
                select(Recipe.cuisine).where(
                    Recipe.submitted_by_id == cook.user_id,
                    Recipe.status == RecipeStatus.approved,
                ).distinct().limit(3)
            )
        ).scalars().all()

        result.append(
            CookOut(
                user_id=str(cook.user_id),
                name=cook.name,
                recipe_count=count_row,
                specialties=list(cuisine_rows),
            )
        )

    return result
