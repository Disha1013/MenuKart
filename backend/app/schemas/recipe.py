from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import Field

from app.schemas.common import ORMModel


class RecipeIngredientInput(ORMModel):
    ingredient_id: UUID
    quantity_per_base_serving: Decimal
    is_optional: bool = False
    notes: str | None = None


class RecipeIngredientRead(ORMModel):
    ingredient_id: UUID
    quantity_per_base_serving: Decimal
    is_optional: bool
    notes: str | None


class RecipeCreate(ORMModel):
    name: str = Field(min_length=1, max_length=200)
    slug: str = Field(min_length=1, max_length=220)
    cuisine: str = Field(min_length=1, max_length=60)
    origin_state: str | None = Field(default=None, max_length=80)
    description: str | None = None
    servings_base: int = Field(default=4, ge=1, le=20)
    calories_per_serving: int = Field(ge=0)
    prep_time_mins: int = Field(default=0, ge=0)
    cook_time_mins: int = Field(default=0, ge=0)
    dietary_tags: list[str] = []
    skillsdrome_video_url: str | None = None
    image_url: str | None = None
    ingredients: list[RecipeIngredientInput] = []


class CatalogIngredientInput(ORMModel):
    type: Literal["catalog"]
    ingredient_id: UUID
    name: str
    quantity: str
    unit: str
    is_optional: bool = False


class CustomIngredientInput(ORMModel):
    type: Literal["custom"]
    name: str
    quantity: str
    unit: str
    is_optional: bool = False


class RecipeSubmitRequest(ORMModel):
    name: str = Field(min_length=1, max_length=200)
    cuisine: str = Field(min_length=1, max_length=60)
    origin_state: str | None = Field(default=None, max_length=80)
    description: str | None = None
    servings_base: int = Field(default=4, ge=1, le=20)
    calories_per_serving: int = Field(ge=0)
    prep_time_mins: int = Field(default=0, ge=0)
    cook_time_mins: int = Field(default=0, ge=0)
    dietary_tags: list[str] = []
    video_url: str | None = None
    ingredients: list[CatalogIngredientInput | CustomIngredientInput] = []


class RecipeRead(ORMModel):
    recipe_id: UUID
    name: str
    slug: str
    cuisine: str
    origin_state: str | None
    description: str | None
    servings_base: int
    calories_per_serving: int
    prep_time_mins: int
    cook_time_mins: int
    dietary_tags: list[str]
    skillsdrome_video_url: str | None
    image_url: str | None
    is_active: bool
    status: str
    submitted_by_id: UUID | None
