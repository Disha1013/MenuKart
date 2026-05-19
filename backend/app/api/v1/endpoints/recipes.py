from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import desc, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Ingredient, Recipe, RecipeIngredient
from app.schemas.recipe import RecipeCreate, RecipeRead

router = APIRouter(prefix="/recipes", tags=["recipes"])


@router.post("", response_model=RecipeRead, status_code=status.HTTP_201_CREATED)
async def create_recipe(payload: RecipeCreate, db: AsyncSession = Depends(get_db)) -> Recipe:
    ingredient_ids = [ri.ingredient_id for ri in payload.ingredients]
    if ingredient_ids:
        found = (
            await db.execute(select(Ingredient.ingredient_id).where(Ingredient.ingredient_id.in_(ingredient_ids)))
        ).scalars().all()
        missing = set(ingredient_ids) - set(found)
        if missing:
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST, f"Unknown ingredient_ids: {sorted(str(m) for m in missing)}"
            )

    data = payload.model_dump(exclude={"ingredients"})
    recipe = Recipe(**data)
    recipe.recipe_ingredients = [
        RecipeIngredient(
            ingredient_id=ri.ingredient_id,
            quantity_per_base_serving=ri.quantity_per_base_serving,
            is_optional=ri.is_optional,
            notes=ri.notes,
        )
        for ri in payload.ingredients
    ]
    db.add(recipe)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Recipe slug already exists")
    await db.refresh(recipe)
    return recipe


@router.get("", response_model=list[RecipeRead])
async def list_recipes(
    cuisine: str | None = Query(default=None),
    diet: str | None = Query(default=None, description="Comma-separated dietary tags e.g. vegan,jain"),
    q: str | None = Query(default=None, description="Search by recipe name"),
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[Recipe]:
    stmt = select(Recipe).where(Recipe.is_active.is_(True)).limit(limit).offset(offset)
    if cuisine:
        stmt = stmt.where(Recipe.cuisine == cuisine)
    if diet:
        tags = [t.strip() for t in diet.split(",") if t.strip()]
        if tags:
            stmt = stmt.where(Recipe.dietary_tags.contains(tags))
    if q:
        tsquery = func.plainto_tsquery("english", q)
        stmt = stmt.where(Recipe.search_vector.op("@@")(tsquery)).order_by(
            desc(func.ts_rank(Recipe.search_vector, tsquery))
        )
    else:
        stmt = stmt.order_by(Recipe.name)
    return (await db.execute(stmt)).scalars().all()


@router.get("/by-slug/{slug}", response_model=RecipeRead)
async def get_recipe_by_slug(slug: str, db: AsyncSession = Depends(get_db)) -> Recipe:
    recipe = (
        await db.execute(select(Recipe).where(Recipe.slug == slug))
    ).scalar_one_or_none()
    if recipe is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recipe not found")
    return recipe


@router.get("/{recipe_id}", response_model=RecipeRead)
async def get_recipe(recipe_id: UUID, db: AsyncSession = Depends(get_db)) -> Recipe:
    recipe = await db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recipe not found")
    return recipe
