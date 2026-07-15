"""Backfill origin_state on existing recipes based on cuisine.

Run after the migration that adds origin_state:
    python -m scripts.backfill_origin_state
"""
import asyncio

from sqlalchemy import select, update

from app.db.session import AsyncSessionLocal
from app.models import Recipe

CUISINE_TO_STATE = {
    "north-indian": "Uttar Pradesh",
    "punjabi": "Punjab",
    "bengali": "West Bengal",
    "gujarati": "Gujarat",
    "maharashtrian": "Maharashtra",
    "south-indian": "Tamil Nadu",
    "snack": "Delhi",
    "sweet": "Rajasthan",
}


async def main():
    async with AsyncSessionLocal() as db:
        for cuisine, state in CUISINE_TO_STATE.items():
            result = await db.execute(
                update(Recipe)
                .where(Recipe.cuisine == cuisine, Recipe.origin_state.is_(None))
                .values(origin_state=state)
            )
            print(f"  {cuisine} → {state}: {result.rowcount} recipes updated")
        await db.commit()
        print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
