"""Bulk seed: ~80 ingredients + 50 curated Indian recipes + 1 supplier.

Idempotent: skips any ingredient/recipe whose name/slug already exists.

Run after `alembic upgrade head`:

    .venv/Scripts/python.exe -m scripts.seed_recipes
"""
import asyncio
from decimal import Decimal

from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models import (
    Ingredient,
    Recipe,
    RecipeIngredient,
    Supplier,
    SupplierIngredient,
)
from scripts.seed_data.ingredients import INGREDIENTS
from scripts.seed_data.recipes import RECIPES


SUPPLIER_NAME = "Local Bazaar Suppliers"


async def _upsert_ingredients(db) -> dict[str, Ingredient]:
    existing = {
        i.name: i
        for i in (await db.execute(select(Ingredient))).scalars().all()
    }
    added = 0
    for name, category, unit, price, allergens, perishable in INGREDIENTS:
        if name in existing:
            continue
        ing = Ingredient(
            name=name,
            category=category,
            unit=unit,
            base_price_per_unit=Decimal(price),
            allergens=list(allergens),
            is_perishable=perishable,
        )
        db.add(ing)
        existing[name] = ing
        added += 1
    await db.flush()
    print(f"  Ingredients: {added} added, {len(existing) - added} already present.")
    return existing


async def _upsert_supplier(db, ingredients: dict[str, Ingredient]) -> Supplier:
    supplier = (
        await db.execute(select(Supplier).where(Supplier.name == SUPPLIER_NAME))
    ).scalar_one_or_none()
    if supplier is None:
        supplier = Supplier(name=SUPPLIER_NAME, city="Bengaluru", contact_email="ops@localbazaar.in")
        db.add(supplier)
        await db.flush()

    existing_links = {
        (link.supplier_id, link.ingredient_id)
        for link in (await db.execute(select(SupplierIngredient))).scalars().all()
    }
    added = 0
    for ing in ingredients.values():
        if (supplier.supplier_id, ing.ingredient_id) in existing_links:
            continue
        db.add(
            SupplierIngredient(
                supplier_id=supplier.supplier_id,
                ingredient_id=ing.ingredient_id,
                price_per_unit=ing.base_price_per_unit,
                lead_time_days=1,
                is_preferred=True,
            )
        )
        added += 1
    await db.flush()
    print(f"  Supplier links: {added} added.")
    return supplier


async def _upsert_recipes(db, ingredients: dict[str, Ingredient]) -> None:
    existing_slugs = {
        r.slug for r in (await db.execute(select(Recipe.slug))).scalars().all()
    }
    added = 0
    skipped = 0
    for r in RECIPES:
        if r["slug"] in existing_slugs:
            skipped += 1
            continue

        missing = [n for n, _ in r["ingredients"] if n not in ingredients]
        if missing:
            print(f"  ! Skipping '{r['name']}' — unknown ingredients: {missing}")
            continue

        recipe = Recipe(
            name=r["name"],
            slug=r["slug"],
            cuisine=r["cuisine"],
            description=r["description"],
            servings_base=4,
            calories_per_serving=r["calories"],
            prep_time_mins=r["prep"],
            cook_time_mins=r["cook"],
            dietary_tags=list(r["tags"]),
        )
        recipe.recipe_ingredients = [
            RecipeIngredient(
                ingredient_id=ingredients[name].ingredient_id,
                quantity_per_base_serving=Decimal(str(qty)),
            )
            for name, qty in r["ingredients"]
        ]
        db.add(recipe)
        added += 1

    print(f"  Recipes: {added} added, {skipped} already present.")


async def main() -> None:
    print("Seeding MenuKart catalog...")
    async with AsyncSessionLocal() as db:
        ingredients = await _upsert_ingredients(db)
        await _upsert_supplier(db, ingredients)
        await _upsert_recipes(db, ingredients)
        await db.commit()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
