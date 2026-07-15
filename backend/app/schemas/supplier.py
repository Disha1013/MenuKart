from decimal import Decimal
from uuid import UUID

from pydantic import EmailStr, Field

from app.schemas.common import ORMModel


class SupplierCreate(ORMModel):
    name: str = Field(min_length=1, max_length=150)
    city: str = Field(min_length=1, max_length=80)
    state: str | None = Field(default=None, max_length=80)
    contact_email: EmailStr | None = None
    contact_phone: str | None = None


class SupplierRead(ORMModel):
    supplier_id: UUID
    name: str
    city: str
    state: str | None
    contact_email: str | None
    contact_phone: str | None
    is_active: bool


class SupplierIngredientLink(ORMModel):
    ingredient_id: UUID
    price_per_unit: Decimal
    lead_time_days: int = 1
    is_preferred: bool = False
