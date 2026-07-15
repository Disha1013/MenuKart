from decimal import Decimal
from uuid import UUID

from pydantic import Field

from app.schemas.common import ORMModel


class BundleGenerateRequest(ORMModel):
    recipe_id: UUID
    servings: int = Field(description="Must be one of 2, 4, 6, 10")


class BundleItemRead(ORMModel):
    bundle_item_id: UUID
    ingredient_id: UUID
    ingredient_name: str
    quantity: Decimal
    unit: str
    supplier_id: UUID | None
    supplier_name: str | None
    line_price: Decimal


class BundleRead(ORMModel):
    bundle_id: UUID
    recipe_id: UUID
    servings: int
    total_calories: int
    total_price: Decimal
    qr_code_url: str | None
    is_active: bool
    items: list[BundleItemRead]
