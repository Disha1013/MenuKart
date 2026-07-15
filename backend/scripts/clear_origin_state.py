import asyncio
from sqlalchemy import update
from app.db.session import AsyncSessionLocal
from app.models import Recipe

async def main():
    async with AsyncSessionLocal() as db:
        await db.execute(update(Recipe).values(origin_state=None))
        await db.commit()
        print("Cleared origin_state on all recipes.")

asyncio.run(main())
