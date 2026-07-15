from decimal import Decimal
from uuid import UUID

from pydantic import Field

from app.schemas.common import ORMModel


class IngredientCreate(ORMModel):
    name: str = Field(min_length=1, max_length=120)
    category: str = Field(min_length=1, max_length=60)
    unit: str = Field(min_length=1, max_length=20)
    base_price_per_unit: Decimal
    allergens: list[str] = []
    is_perishable: bool = False


class IngredientRead(ORMModel):
    ingredient_id: UUID
    name: str
    category: str
    unit: str
    base_price_per_unit: Decimal
    allergens: list[str]
    is_perishable: bool


class IngredientSupplierRead(ORMModel):
    supplier_id: UUID
    supplier_name: str
    price_per_unit: Decimal
    lead_time_days: int
    is_preferred: bool
