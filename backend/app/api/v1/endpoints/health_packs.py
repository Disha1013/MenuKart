from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.models import HealthCondition, HealthPack, HealthPackRecipe, Recipe

router = APIRouter(prefix="/health-packs", tags=["health-packs"])


class RecipeOut(BaseModel):
    recipe_id: UUID
    name: str
    slug: str
    cuisine: str
    calories_per_serving: int
    dietary_tags: list[str]
    day_of_plan: int


class HealthPackOut(BaseModel):
    health_pack_id: UUID
    name: str
    condition: str
    description: str | None
    price: float
    recipes: list[RecipeOut]


@router.get("", response_model=list[HealthPackOut])
async def list_health_packs(db: AsyncSession = Depends(get_db)) -> list[HealthPackOut]:
    rows = (
        await db.execute(
            select(HealthPack)
            .where(HealthPack.is_active.is_(True))
            .options(
                selectinload(HealthPack.recipes).selectinload(HealthPackRecipe.recipe)
            )
            .order_by(HealthPack.condition)
        )
    ).scalars().all()

    return [
        HealthPackOut(
            health_pack_id=hp.health_pack_id,
            name=hp.name,
            condition=hp.condition.value,
            description=hp.description,
            price=float(hp.price),
            recipes=[
                RecipeOut(
                    recipe_id=hpr.recipe.recipe_id,
                    name=hpr.recipe.name,
                    slug=hpr.recipe.slug,
                    cuisine=hpr.recipe.cuisine,
                    calories_per_serving=hpr.recipe.calories_per_serving,
                    dietary_tags=hpr.recipe.dietary_tags,
                    day_of_plan=hpr.day_of_plan,
                )
                for hpr in sorted(hp.recipes, key=lambda r: r.day_of_plan)
                if hpr.recipe is not None
            ],
        )
        for hp in rows
    ]


@router.get("/{condition}", response_model=list[HealthPackOut])
async def list_by_condition(
    condition: str, db: AsyncSession = Depends(get_db)
) -> list[HealthPackOut]:
    try:
        cond = HealthCondition(condition)
    except ValueError:
        raise HTTPException(400, f"Unknown condition '{condition}'")

    rows = (
        await db.execute(
            select(HealthPack)
            .where(HealthPack.condition == cond, HealthPack.is_active.is_(True))
            .options(
                selectinload(HealthPack.recipes).selectinload(HealthPackRecipe.recipe)
            )
        )
    ).scalars().all()

    return [
        HealthPackOut(
            health_pack_id=hp.health_pack_id,
            name=hp.name,
            condition=hp.condition.value,
            description=hp.description,
            price=float(hp.price),
            recipes=[
                RecipeOut(
                    recipe_id=hpr.recipe.recipe_id,
                    name=hpr.recipe.name,
                    slug=hpr.recipe.slug,
                    cuisine=hpr.recipe.cuisine,
                    calories_per_serving=hpr.recipe.calories_per_serving,
                    dietary_tags=hpr.recipe.dietary_tags,
                    day_of_plan=hpr.day_of_plan,
                )
                for hpr in sorted(hp.recipes, key=lambda r: r.day_of_plan)
                if hpr.recipe is not None
            ],
        )
        for hp in rows
    ]
