from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Ingredient, Supplier, SupplierIngredient
from app.schemas.supplier import SupplierCreate, SupplierIngredientLink, SupplierRead

router = APIRouter(prefix="/suppliers", tags=["suppliers"])


@router.post("", response_model=SupplierRead, status_code=status.HTTP_201_CREATED)
async def create_supplier(payload: SupplierCreate, db: AsyncSession = Depends(get_db)) -> Supplier:
    supplier = Supplier(**payload.model_dump())
    db.add(supplier)
    await db.commit()
    await db.refresh(supplier)
    return supplier


@router.get("", response_model=list[SupplierRead])
async def list_suppliers(
    state: str | None = Query(default=None, description="Filter by Indian state"),
    db: AsyncSession = Depends(get_db),
) -> list[Supplier]:
    stmt = select(Supplier).where(Supplier.is_active.is_(True)).order_by(Supplier.name)
    if state:
        stmt = stmt.where(Supplier.state == state)
    return (await db.execute(stmt)).scalars().all()


@router.post("/{supplier_id}/ingredients", status_code=status.HTTP_201_CREATED)
async def link_ingredient(
    supplier_id: UUID, payload: SupplierIngredientLink, db: AsyncSession = Depends(get_db)
) -> dict[str, str]:
    if await db.get(Supplier, supplier_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Supplier not found")
    if await db.get(Ingredient, payload.ingredient_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Ingredient not found")
    link = SupplierIngredient(supplier_id=supplier_id, **payload.model_dump())
    db.add(link)
    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, "Link already exists")
    return {"status": "linked"}
