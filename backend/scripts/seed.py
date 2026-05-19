"""Minimal seed: a couple of ingredients, one supplier, one recipe (Biryani-for-4).

Run AFTER `alembic upgrade head`:

    .venv/Scripts/python.exe -m scripts.seed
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


SEED_INGREDIENTS = [
    {"name": "Basmati Rice",   "category": "grain",     "unit": "g",  "base_price_per_unit": "0.20"},
    {"name": "Chicken",        "category": "meat",      "unit": "g",  "base_price_per_unit": "0.35"},
    {"name": "Onion",          "category": "vegetable", "unit": "g",  "base_price_per_unit": "0.06"},
    {"name": "Tomato",         "category": "vegetable", "unit": "g",  "base_price_per_unit": "0.08"},
    {"name": "Ghee",           "category": "dairy",     "unit": "ml", "base_price_per_unit": "0.80"},
    {"name": "Biryani Masala", "category": "spice",     "unit": "g",  "base_price_per_unit": "1.20"},
    {"name": "Yogurt",         "category": "dairy",     "unit": "ml", "base_price_per_unit": "0.15"},
    {"name": "Mint Leaves",    "category": "garnish",   "unit": "g",  "base_price_per_unit": "0.40"},
]

# quantity_per_base_serving (for servings_base = 4)
BIRYANI_RECIPE_INGREDIENTS = [
    ("Basmati Rice",   Decimal("250")),
    ("Chicken",        Decimal("200")),
    ("Onion",          Decimal("100")),
    ("Tomato",         Decimal("75")),
    ("Ghee",           Decimal("30")),
    ("Biryani Masala", Decimal("15")),
    ("Yogurt",         Decimal("80")),
    ("Mint Leaves",    Decimal("10")),
]


async def main() -> None:
    async with AsyncSessionLocal() as db:
        existing = (
            await db.execute(select(Recipe).where(Recipe.slug == "chicken-biryani"))
        ).scalar_one_or_none()
        if existing is not None:
            print("Seed already present (chicken-biryani recipe exists). Nothing to do.")
            return

        ingredient_by_name: dict[str, Ingredient] = {}
        for row in SEED_INGREDIENTS:
            ing = Ingredient(
                name=row["name"],
                category=row["category"],
                unit=row["unit"],
                base_price_per_unit=Decimal(row["base_price_per_unit"]),
            )
            db.add(ing)
            ingredient_by_name[row["name"]] = ing
        await db.flush()

        supplier = Supplier(name="Local Bazaar Suppliers", city="Bengaluru", contact_email="ops@localbazaar.in")
        db.add(supplier)
        await db.flush()

        for name, ing in ingredient_by_name.items():
            db.add(
                SupplierIngredient(
                    supplier_id=supplier.supplier_id,
                    ingredient_id=ing.ingredient_id,
                    price_per_unit=ing.base_price_per_unit,
                    lead_time_days=1,
                    is_preferred=True,
                )
            )

        recipe = Recipe(
            name="Chicken Biryani",
            slug="chicken-biryani",
            cuisine="north-indian",
            description="Aromatic basmati rice layered with marinated chicken and spices.",
            servings_base=4,
            calories_per_serving=620,
            prep_time_mins=20,
            cook_time_mins=45,
            dietary_tags=["halal"],
            skillsdrome_video_url="https://skillsdrome.example.com/videos/chicken-biryani",
        )
        recipe.recipe_ingredients = [
            RecipeIngredient(
                ingredient_id=ingredient_by_name[name].ingredient_id,
                quantity_per_base_serving=qty,
            )
            for name, qty in BIRYANI_RECIPE_INGREDIENTS
        ]
        db.add(recipe)

        await db.commit()
        print(f"Seeded recipe '{recipe.name}' (recipe_id={recipe.recipe_id}) with {len(BIRYANI_RECIPE_INGREDIENTS)} ingredients.")


if __name__ == "__main__":
    asyncio.run(main())
