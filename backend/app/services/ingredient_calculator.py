"""Ingredient calculator (PRD §1.4.1, IMPLEMENTATION.md step 1.5).

Scales `recipe_ingredient.quantity_per_base_serving * servings`, picks the
preferred supplier per ingredient, and assembles a Bundle + BundleItems.
"""
from __future__ import annotations

import base64
import io
from decimal import ROUND_HALF_UP, Decimal
from uuid import UUID

import qrcode
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Bundle, BundleItem, Ingredient, Recipe, RecipeIngredient, Supplier, SupplierIngredient

QUANTITY_QUANTUM = Decimal("0.001")
PRICE_QUANTUM = Decimal("0.01")


def _scale_quantity(per_base: Decimal, servings: int, base: int) -> Decimal:
    return (per_base * Decimal(servings) / Decimal(base)).quantize(QUANTITY_QUANTUM, rounding=ROUND_HALF_UP)


def _scale_price(unit_price: Decimal, quantity: Decimal) -> Decimal:
    return (unit_price * quantity).quantize(PRICE_QUANTUM, rounding=ROUND_HALF_UP)


async def _preferred_supplier_map(
    db: AsyncSession, ingredient_ids: list[UUID]
) -> dict[UUID, SupplierIngredient]:
    """Return ingredient_id -> preferred SupplierIngredient (cheapest if no preferred flag)."""
    if not ingredient_ids:
        return {}

    rows = (
        await db.execute(
            select(SupplierIngredient).where(SupplierIngredient.ingredient_id.in_(ingredient_ids))
        )
    ).scalars().all()

    by_ingredient: dict[UUID, list[SupplierIngredient]] = {}
    for si in rows:
        by_ingredient.setdefault(si.ingredient_id, []).append(si)

    result: dict[UUID, SupplierIngredient] = {}
    for ing_id, candidates in by_ingredient.items():
        preferred = [c for c in candidates if c.is_preferred]
        chosen = preferred[0] if preferred else min(candidates, key=lambda c: c.price_per_unit)
        result[ing_id] = chosen
    return result


def _make_qr_data_url(data: str) -> str:
    qr = qrcode.QRCode(version=1, box_size=5, border=2)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


async def calculate_bundle(db: AsyncSession, recipe_id: UUID, servings: int) -> Bundle:
    """Build (or refresh) a Bundle row for `recipe_id` × `servings`.

    Returns a persisted Bundle with `items` populated.
    """
    if servings < 1 or servings > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="servings must be between 1 and 100",
        )

    recipe = (
        await db.execute(
            select(Recipe)
            .where(Recipe.recipe_id == recipe_id, Recipe.is_active.is_(True))
            .options(selectinload(Recipe.recipe_ingredients).selectinload(RecipeIngredient.ingredient))
        )
    ).scalar_one_or_none()
    if recipe is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")

    if not recipe.recipe_ingredients:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Recipe has no ingredients defined",
        )

    ingredient_ids = [ri.ingredient_id for ri in recipe.recipe_ingredients]
    supplier_map = await _preferred_supplier_map(db, ingredient_ids)

    items: list[BundleItem] = []
    total_price = Decimal("0.00")
    for ri in recipe.recipe_ingredients:
        qty = _scale_quantity(ri.quantity_per_base_serving, servings, recipe.servings_base)
        supplier_link = supplier_map.get(ri.ingredient_id)
        unit_price = supplier_link.price_per_unit if supplier_link else ri.ingredient.base_price_per_unit
        line_price = _scale_price(unit_price, qty)
        total_price += line_price

        items.append(
            BundleItem(
                ingredient_id=ri.ingredient_id,
                quantity=qty,
                unit=ri.ingredient.unit,
                supplier_id=supplier_link.supplier_id if supplier_link else None,
                line_price=line_price,
            )
        )

    existing = (
        await db.execute(
            select(Bundle).where(Bundle.recipe_id == recipe_id, Bundle.servings == servings)
        )
    ).scalar_one_or_none()
    if existing is not None:
        await db.delete(existing)
        await db.flush()

    bundle = Bundle(
        recipe_id=recipe_id,
        servings=servings,
        total_calories=recipe.calories_per_serving * servings,
        total_price=total_price.quantize(PRICE_QUANTUM, rounding=ROUND_HALF_UP),
        qr_code_url=_make_qr_data_url(f"MenuKart | {recipe.name} | {servings} servings | Total: ₹{total_price}"),
        items=items,
    )
    db.add(bundle)
    await db.commit()

    bundle = (
        await db.execute(
            select(Bundle)
            .where(Bundle.bundle_id == bundle.bundle_id)
            .options(
                selectinload(Bundle.items).selectinload(BundleItem.ingredient),
                selectinload(Bundle.items).selectinload(BundleItem.supplier),
            )
        )
    ).scalar_one()
    return bundle
