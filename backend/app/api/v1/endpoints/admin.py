from decimal import Decimal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_admin_user
from app.db.session import get_db
from app.models import Ingredient, Recipe, RecipeIngredient, RecipeStatus, User
from app.schemas.recipe import RecipeRead

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/recipes", response_model=list[RecipeRead])
async def list_recipes_by_status(
    recipe_status: str = Query(default="pending"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> list[Recipe]:
    try:
        s = RecipeStatus(recipe_status)
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Invalid status: {recipe_status}")
    return (
        await db.execute(select(Recipe).where(Recipe.status == s).order_by(Recipe.created_at.desc()))
    ).scalars().all()


@router.post("/recipes/{recipe_id}/approve", response_model=RecipeRead)
async def approve_recipe(
    recipe_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> Recipe:
    recipe = await db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recipe not found")
    if recipe.status != RecipeStatus.pending:
        raise HTTPException(status.HTTP_409_CONFLICT, f"Recipe is already {recipe.status.value}")

    # Create RecipeIngredient entries from submission_ingredients
    if recipe.submission_ingredients:
        for item in recipe.submission_ingredients:
            if item.get("type") == "catalog":
                ing = await db.get(Ingredient, UUID(item["ingredient_id"]))
                if ing:
                    db.add(RecipeIngredient(
                        recipe_id=recipe.recipe_id,
                        ingredient_id=ing.ingredient_id,
                        quantity_per_base_serving=Decimal(item.get("quantity", "1")),
                        is_optional=item.get("is_optional", False),
                    ))
            else:
                # Custom ingredient — create a new Ingredient entry
                existing = (
                    await db.execute(select(Ingredient).where(Ingredient.name == item["name"]))
                ).scalar_one_or_none()
                if existing is None:
                    existing = Ingredient(
                        name=item["name"],
                        category="other",
                        unit=item.get("unit", "g"),
                        base_price_per_unit=Decimal("0.00"),
                        allergens=[],
                        is_perishable=False,
                    )
                    db.add(existing)
                    await db.flush()
                db.add(RecipeIngredient(
                    recipe_id=recipe.recipe_id,
                    ingredient_id=existing.ingredient_id,
                    quantity_per_base_serving=Decimal(item.get("quantity", "1")),
                    is_optional=item.get("is_optional", False),
                ))

    recipe.status = RecipeStatus.approved
    recipe.is_active = True
    await db.commit()
    await db.refresh(recipe)
    return recipe


@router.post("/recipes/{recipe_id}/reject", response_model=RecipeRead)
async def reject_recipe(
    recipe_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_admin_user),
) -> Recipe:
    recipe = await db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recipe not found")
    if recipe.status != RecipeStatus.pending:
        raise HTTPException(status.HTTP_409_CONFLICT, f"Recipe is already {recipe.status.value}")
    recipe.status = RecipeStatus.rejected
    await db.commit()
    await db.refresh(recipe)
    return recipe
