"""Seed health packs and leftover suggestions.

Usage (from backend/):
    python scripts/seed_health_packs.py
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from decimal import Decimal
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker

from app.core.config import get_settings
from app.models import (
    HealthCondition, HealthPack, HealthPackRecipe,
    LeftoverSuggestion, Recipe,
)

settings = get_settings()
engine = create_async_engine(settings.DATABASE_URL)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

HEALTH_PACKS_DEF = [
    {
        "condition": HealthCondition.diabetes,
        "name": "Diabetes Care Kit",
        "description": "Low-GI, fibre-rich meals curated to stabilise blood sugar. Every recipe is diabetologist-reviewed.",
        "price": Decimal("1299.00"),
        "dietary_tags_filter": ["low-sugar", "diabetic-friendly", "vegan", "vegetarian", "low-carb"],
    },
    {
        "condition": HealthCondition.kidney,
        "name": "Kidney Care Kit",
        "description": "Low-sodium, low-phosphorus recipes to protect kidney function. Potassium-controlled portions.",
        "price": Decimal("1399.00"),
        "dietary_tags_filter": ["low-sodium", "vegan", "vegetarian"],
    },
    {
        "condition": HealthCondition.obesity,
        "name": "Weight Management Kit",
        "description": "High-protein, calorie-conscious bundles to support healthy and sustainable weight loss.",
        "price": Decimal("1199.00"),
        "dietary_tags_filter": ["low-calorie", "high-protein", "vegan", "vegetarian"],
    },
    {
        "condition": HealthCondition.cancer,
        "name": "Cancer Recovery Kit",
        "description": "Antioxidant-rich, easy-to-digest recipes to support immunity and recovery during treatment.",
        "price": Decimal("1499.00"),
        "dietary_tags_filter": ["vegan", "vegetarian", "gluten-free"],
    },
    {
        "condition": HealthCondition.pregnancy,
        "name": "Pregnancy Nutrition Kit",
        "description": "Folate, iron, and calcium-rich recipes for every trimester. Safe, nourishing, and delicious.",
        "price": Decimal("1399.00"),
        "dietary_tags_filter": ["vegetarian", "jain", "vegan"],
    },
]


async def seed(db: AsyncSession) -> None:
    print("Fetching recipes...")
    all_recipes = (
        await db.execute(select(Recipe).where(Recipe.is_active.is_(True)).limit(100))
    ).scalars().all()

    if not all_recipes:
        print("No active recipes found. Run seed_recipes.py first.")
        return

    print(f"Found {len(all_recipes)} active recipes.")

    for pack_def in HEALTH_PACKS_DEF:
        # Check if pack already exists
        existing = (
            await db.execute(
                select(HealthPack).where(HealthPack.condition == pack_def["condition"])
            )
        ).scalar_one_or_none()
        if existing:
            print(f"  Skipping {pack_def['condition'].value} — already seeded.")
            continue

        # Pick 5 recipes that match dietary tags, fall back to any
        tags_filter = pack_def["dietary_tags_filter"]
        matched = [
            r for r in all_recipes
            if any(t in r.dietary_tags for t in tags_filter)
        ]
        if not matched:
            matched = all_recipes
        chosen = matched[:5]

        hp = HealthPack(
            condition=pack_def["condition"],
            name=pack_def["name"],
            description=pack_def["description"],
            price=pack_def["price"],
            is_active=True,
        )
        db.add(hp)
        await db.flush()

        for day, recipe in enumerate(chosen, start=1):
            db.add(HealthPackRecipe(
                health_pack_id=hp.health_pack_id,
                recipe_id=recipe.recipe_id,
                day_of_plan=day,
            ))

        print(f"  Created {pack_def['name']} with {len(chosen)} recipes.")

    await db.commit()

    # Seed a handful of leftover suggestions
    print("Seeding leftover suggestions...")
    if len(all_recipes) >= 4:
        pairs = [
            (all_recipes[0], all_recipes[1], ["cooked rice", "dal", "vegetables"]),
            (all_recipes[1], all_recipes[2], ["onions", "tomatoes", "spices"]),
            (all_recipes[2], all_recipes[3], ["yogurt", "curry leaves", "lemon"]),
        ]
        for src, nxt, ingredients in pairs:
            existing_ls = (
                await db.execute(
                    select(LeftoverSuggestion).where(
                        LeftoverSuggestion.recipe_id == src.recipe_id,
                        LeftoverSuggestion.next_recipe_id == nxt.recipe_id,
                    )
                )
            ).scalar_one_or_none()
            if not existing_ls:
                db.add(LeftoverSuggestion(
                    recipe_id=src.recipe_id,
                    next_recipe_id=nxt.recipe_id,
                    leftover_ingredients=ingredients,
                ))
        await db.commit()
        print("  Leftover suggestions seeded.")

    print("Done.")


async def main() -> None:
    async with SessionLocal() as db:
        await seed(db)


if __name__ == "__main__":
    asyncio.run(main())
