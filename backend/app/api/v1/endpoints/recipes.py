import re
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Query, Request, UploadFile, status
from sqlalchemy import desc, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.deps import get_current_user
from app.db.session import get_db
from app.models import Ingredient, LeftoverSuggestion, Recipe, RecipeIngredient, RecipeStatus, User
from app.schemas.recipe import RecipeCreate, RecipeRead, RecipeSubmitRequest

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
    state: str | None = Query(default=None, description="Filter by origin state e.g. Punjab"),
    diet: str | None = Query(default=None, description="Comma-separated dietary tags e.g. vegan,jain"),
    q: str | None = Query(default=None, description="Search by recipe name"),
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[Recipe]:
    stmt = select(Recipe).where(Recipe.is_active.is_(True)).limit(limit).offset(offset)
    if cuisine:
        stmt = stmt.where(Recipe.cuisine == cuisine)
    if state:
        stmt = stmt.where(Recipe.origin_state == state)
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


@router.post("/upload-video")
async def upload_video(
    request: Request,
    file: UploadFile = File(...),
    current: User = Depends(get_current_user),
) -> dict:
    if not file.content_type or not file.content_type.startswith("video/"):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "File must be a video")
    content = await file.read()
    if len(content) > 100 * 1024 * 1024:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Video must be under 100 MB")
    upload_dir = Path("uploads/videos")
    upload_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(file.filename or "video.mp4").suffix or ".mp4"
    filename = f"{uuid4()}{ext}"
    with open(upload_dir / filename, "wb") as f:
        f.write(content)
    base = str(request.base_url).rstrip("/")
    return {"url": f"{base}/uploads/videos/{filename}"}


@router.post("/submit", response_model=RecipeRead, status_code=status.HTTP_201_CREATED)
async def submit_recipe(
    payload: RecipeSubmitRequest,
    current: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> Recipe:
    slug = re.sub(r"[^a-z0-9]+", "-", payload.name.lower()).strip("-")
    base_slug = slug
    counter = 1
    while (await db.execute(select(Recipe.recipe_id).where(Recipe.slug == slug))).scalar_one_or_none():
        slug = f"{base_slug}-{counter}"
        counter += 1

    recipe = Recipe(
        name=payload.name,
        slug=slug,
        cuisine=payload.cuisine,
        origin_state=payload.origin_state,
        description=payload.description,
        servings_base=payload.servings_base,
        calories_per_serving=payload.calories_per_serving,
        prep_time_mins=payload.prep_time_mins,
        cook_time_mins=payload.cook_time_mins,
        dietary_tags=payload.dietary_tags,
        skillsdrome_video_url=payload.video_url,
        is_active=False,
        status=RecipeStatus.pending,
        submitted_by_id=current.user_id,
        submission_ingredients=[i.model_dump(mode="json") for i in payload.ingredients],
    )
    db.add(recipe)
    await db.commit()
    await db.refresh(recipe)
    return recipe


@router.get("/by-slug/{slug}", response_model=RecipeRead)
async def get_recipe_by_slug(slug: str, db: AsyncSession = Depends(get_db)) -> Recipe:
    recipe = (
        await db.execute(select(Recipe).where(Recipe.slug == slug))
    ).scalar_one_or_none()
    if recipe is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recipe not found")
    return recipe


@router.get("/{recipe_id}/leftover-suggestions")
async def leftover_suggestions(recipe_id: UUID, db: AsyncSession = Depends(get_db)) -> list[dict]:
    rows = (
        await db.execute(
            select(LeftoverSuggestion)
            .where(LeftoverSuggestion.recipe_id == recipe_id)
            .limit(3)
        )
    ).scalars().all()

    result = []
    for row in rows:
        next_r = await db.get(Recipe, row.next_recipe_id)
        if next_r and next_r.is_active:
            ingredients_str = ", ".join(row.leftover_ingredients[:3])
            result.append({
                "name": next_r.name,
                "slug": next_r.slug,
                "reason": f"Uses leftover {ingredients_str}" if ingredients_str else "Great next-day meal",
            })
    return result


@router.get("/{recipe_id}", response_model=RecipeRead)
async def get_recipe(recipe_id: UUID, db: AsyncSession = Depends(get_db)) -> Recipe:
    recipe = await db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Recipe not found")
    return recipe
