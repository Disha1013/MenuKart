from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.bundle import BundleGenerateRequest, BundleRead
from app.services.ingredient_calculator import calculate_bundle

router = APIRouter(prefix="/bundles", tags=["bundles"])


@router.post("/generate", response_model=BundleRead, status_code=status.HTTP_201_CREATED)
async def generate_bundle(payload: BundleGenerateRequest, db: AsyncSession = Depends(get_db)):
    return await calculate_bundle(db, payload.recipe_id, payload.servings)
