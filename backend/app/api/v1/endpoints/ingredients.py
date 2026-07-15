from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Ingredient, Supplier, SupplierIngredient
from app.schemas.ingredient import IngredientCreate, IngredientRead, IngredientSupplierRead

router = APIRouter(prefix="/ingredients", tags=["ingredients"])


@router.post("", response_model=IngredientRead, status_code=status.HTTP_201_CREATED)
async def create_ingredient(payload: IngredientCreate, db: AsyncSession = Depends(get_db)) -> Ingredient:
    ingredient = Ingredient(**payload.model_dump())
    db.add(ingredient)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Ingredient name already exists")
    await db.refresh(ingredient)
    return ingredient


@router.get("", response_model=list[IngredientRead])
async def list_ingredients(
    category: str | None = Query(default=None),
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
    db: AsyncSession = Depends(get_db),
) -> list[Ingredient]:
    stmt = select(Ingredient).order_by(Ingredient.name).limit(limit).offset(offset)
    if category:
        stmt = stmt.where(Ingredient.category == category)
    return (await db.execute(stmt)).scalars().all()


@router.get("/{ingredient_id}", response_model=IngredientRead)
async def get_ingredient(ingredient_id: UUID, db: AsyncSession = Depends(get_db)) -> Ingredient:
    ingredient = await db.get(Ingredient, ingredient_id)
    if ingredient is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ingredient not found")
    return ingredient


@router.get("/{ingredient_id}/suppliers", response_model=list[IngredientSupplierRead])
async def list_ingredient_suppliers(ingredient_id: UUID, db: AsyncSession = Depends(get_db)):
    if await db.get(Ingredient, ingredient_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ingredient not found")
    rows = (
        await db.execute(
            select(SupplierIngredient, Supplier.name.label("supplier_name"))
            .join(Supplier, Supplier.supplier_id == SupplierIngredient.supplier_id)
            .where(SupplierIngredient.ingredient_id == ingredient_id)
            .order_by(SupplierIngredient.is_preferred.desc(), SupplierIngredient.price_per_unit)
        )
    ).all()
    return [
        IngredientSupplierRead(
            supplier_id=si.supplier_id,
            supplier_name=name,
            price_per_unit=si.price_per_unit,
            lead_time_days=si.lead_time_days,
            is_preferred=si.is_preferred,
        )
        for si, name in rows
    ]
