"""All SQLAlchemy models for MenuKart.

Naming follows ERD §1: snake_case singular table names, PK = `<entity>_id` (UUID v4).
Every table inherits TimestampMixin (`created_at`, `updated_at`).
"""
from __future__ import annotations

import enum
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Computed,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import ARRAY, ENUM as PG_ENUM, JSONB, TSVECTOR, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin


# ====================================================================
# Enums
# ====================================================================
class UserRole(str, enum.Enum):
    customer = "customer"
    cook = "cook"
    dietician = "dietician"
    admin = "admin"


class RecipeStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class HealthCondition(str, enum.Enum):
    diabetes = "diabetes"
    kidney = "kidney"
    cancer = "cancer"
    obesity = "obesity"
    pregnancy = "pregnancy"


class SubscriptionPlanType(str, enum.Enum):
    weekly = "weekly"
    monthly = "monthly"


class SubscriptionStatus(str, enum.Enum):
    active = "active"
    paused = "paused"
    cancelled = "cancelled"


class SubscriptionDeliveryStatus(str, enum.Enum):
    pending = "pending"
    dispatched = "dispatched"
    delivered = "delivered"
    skipped = "skipped"


class CommunityBundleQCStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class OrderStatus(str, enum.Enum):
    pending = "pending"
    paid = "paid"
    packed = "packed"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"
    refunded = "refunded"


class PaymentStatus(str, enum.Enum):
    created = "created"
    authorized = "authorized"
    captured = "captured"
    failed = "failed"
    refunded = "refunded"


class ShipmentStatus(str, enum.Enum):
    created = "created"
    manifested = "manifested"
    in_transit = "in_transit"
    out_for_delivery = "out_for_delivery"
    delivered = "delivered"
    rto = "rto"


# ====================================================================
# Users & Addresses
# ====================================================================
class User(Base, TimestampMixin):
    __tablename__ = "user"

    user_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(180), unique=True, nullable=False, index=True)
    phone: Mapped[str | None] = mapped_column(String(20), unique=True, nullable=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    dietary_prefs: Mapped[list[str]] = mapped_column(ARRAY(String(20)), default=list, server_default="{}")
    health_conditions: Mapped[list[str]] = mapped_column(ARRAY(String(20)), default=list, server_default="{}")
    role: Mapped[UserRole] = mapped_column(
        PG_ENUM(UserRole, name="user_role"), default=UserRole.customer, nullable=False
    )
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    addresses = relationship("Address", back_populates="user", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="user")
    subscriptions = relationship("Subscription", back_populates="user")
    community_bundles = relationship(
        "CommunityBundle", back_populates="cook", foreign_keys="CommunityBundle.cook_id"
    )
    reviews = relationship("Review", back_populates="user")
    cart = relationship("Cart", back_populates="user", uselist=False)


class Address(Base, TimestampMixin):
    __tablename__ = "address"

    address_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("user.user_id", ondelete="CASCADE"), nullable=False, index=True
    )
    line1: Mapped[str] = mapped_column(String(200), nullable=False)
    line2: Mapped[str | None] = mapped_column(String(200), nullable=True)
    city: Mapped[str] = mapped_column(String(80), nullable=False)
    state: Mapped[str] = mapped_column(String(80), nullable=False)
    pincode: Mapped[str] = mapped_column(String(12), nullable=False)
    country: Mapped[str] = mapped_column(String(80), nullable=False, default="India")
    geo: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    user = relationship("User", back_populates="addresses")


# ====================================================================
# Ingredients & Suppliers
# ====================================================================
class Ingredient(Base, TimestampMixin):
    __tablename__ = "ingredient"

    ingredient_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)
    base_price_per_unit: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    allergens: Mapped[list[str]] = mapped_column(ARRAY(String(40)), default=list, server_default="{}")
    is_perishable: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    recipe_ingredients = relationship("RecipeIngredient", back_populates="ingredient")
    supplier_ingredients = relationship("SupplierIngredient", back_populates="ingredient")


class Supplier(Base, TimestampMixin):
    __tablename__ = "supplier"

    supplier_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    city: Mapped[str] = mapped_column(String(80), nullable=False)
    state: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    contact_email: Mapped[str | None] = mapped_column(String(180), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    supplier_ingredients = relationship("SupplierIngredient", back_populates="supplier")


class SupplierIngredient(Base, TimestampMixin):
    __tablename__ = "supplier_ingredient"

    supplier_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("supplier.supplier_id", ondelete="CASCADE"), primary_key=True
    )
    ingredient_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("ingredient.ingredient_id", ondelete="CASCADE"), primary_key=True
    )
    price_per_unit: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    lead_time_days: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_preferred: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    supplier = relationship("Supplier", back_populates="supplier_ingredients")
    ingredient = relationship("Ingredient", back_populates="supplier_ingredients")


# ====================================================================
# Recipes & Bundles
# ====================================================================
class Recipe(Base, TimestampMixin):
    __tablename__ = "recipe"
    __table_args__ = (
        Index("ix_recipe_search_vector", "search_vector", postgresql_using="gin"),
    )

    recipe_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    slug: Mapped[str] = mapped_column(String(220), unique=True, nullable=False, index=True)
    cuisine: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    origin_state: Mapped[str | None] = mapped_column(String(80), nullable=True, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    servings_base: Mapped[int] = mapped_column(Integer, default=4, nullable=False)
    calories_per_serving: Mapped[int] = mapped_column(Integer, nullable=False)
    prep_time_mins: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    cook_time_mins: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    dietary_tags: Mapped[list[str]] = mapped_column(ARRAY(String(20)), default=list, server_default="{}")
    skillsdrome_video_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    image_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    status: Mapped[RecipeStatus] = mapped_column(
        PG_ENUM(RecipeStatus, name="recipe_status", create_type=True),
        default=RecipeStatus.approved,
        nullable=False,
        server_default="approved",
    )
    submitted_by_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("user.user_id", ondelete="SET NULL"), nullable=True
    )
    submission_ingredients: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    search_vector: Mapped[str | None] = mapped_column(
        TSVECTOR,
        Computed(
            "setweight(to_tsvector('english', coalesce(name, '')), 'A') || "
            "setweight(to_tsvector('english', coalesce(description, '')), 'B')",
            persisted=True,
        ),
        nullable=True,
    )

    recipe_ingredients = relationship(
        "RecipeIngredient", back_populates="recipe", cascade="all, delete-orphan"
    )
    bundles = relationship("Bundle", back_populates="recipe", cascade="all, delete-orphan")


class RecipeIngredient(Base, TimestampMixin):
    __tablename__ = "recipe_ingredient"

    recipe_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("recipe.recipe_id", ondelete="CASCADE"), primary_key=True
    )
    ingredient_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("ingredient.ingredient_id", ondelete="CASCADE"), primary_key=True
    )
    quantity_per_base_serving: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    is_optional: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    recipe = relationship("Recipe", back_populates="recipe_ingredients")
    ingredient = relationship("Ingredient", back_populates="recipe_ingredients")


class Bundle(Base, TimestampMixin):
    __tablename__ = "bundle"
    __table_args__ = (UniqueConstraint("recipe_id", "servings", name="uq_bundle_recipe_servings"),)

    bundle_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    recipe_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("recipe.recipe_id", ondelete="CASCADE"), nullable=False, index=True
    )
    servings: Mapped[int] = mapped_column(Integer, nullable=False)
    total_calories: Mapped[int] = mapped_column(Integer, nullable=False)
    total_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    qr_code_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    recipe = relationship("Recipe", back_populates="bundles")
    items = relationship("BundleItem", back_populates="bundle", cascade="all, delete-orphan")


class BundleItem(Base, TimestampMixin):
    __tablename__ = "bundle_item"

    bundle_item_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    bundle_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("bundle.bundle_id", ondelete="CASCADE"), nullable=False, index=True
    )
    ingredient_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("ingredient.ingredient_id"), nullable=False
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)
    supplier_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("supplier.supplier_id"), nullable=True
    )
    line_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False, server_default="0")

    bundle = relationship("Bundle", back_populates="items")
    ingredient = relationship("Ingredient")
    supplier = relationship("Supplier")

    @property
    def ingredient_name(self) -> str:
        return self.ingredient.name if self.ingredient else ""

    @property
    def supplier_name(self) -> str | None:
        return self.supplier.name if self.supplier else None


# ====================================================================
# Health Packs
# ====================================================================
class HealthPack(Base, TimestampMixin):
    __tablename__ = "health_pack"

    health_pack_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    condition: Mapped[HealthCondition] = mapped_column(
        PG_ENUM(HealthCondition, name="health_condition"), nullable=False, index=True
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    dietician_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=True
    )
    certified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    dietician = relationship("User")
    recipes = relationship("HealthPackRecipe", back_populates="health_pack", cascade="all, delete-orphan")


class HealthPackRecipe(Base, TimestampMixin):
    __tablename__ = "health_pack_recipe"

    health_pack_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("health_pack.health_pack_id", ondelete="CASCADE"), primary_key=True
    )
    recipe_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("recipe.recipe_id", ondelete="CASCADE"), primary_key=True
    )
    day_of_plan: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    health_pack = relationship("HealthPack", back_populates="recipes")
    recipe = relationship("Recipe")


# ====================================================================
# Subscriptions
# ====================================================================
class Subscription(Base, TimestampMixin):
    __tablename__ = "subscription"

    subscription_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("user.user_id", ondelete="CASCADE"), nullable=False, index=True
    )
    plan_type: Mapped[SubscriptionPlanType] = mapped_column(
        PG_ENUM(SubscriptionPlanType, name="subscription_plan_type"), nullable=False
    )
    status: Mapped[SubscriptionStatus] = mapped_column(
        PG_ENUM(SubscriptionStatus, name="subscription_status"),
        default=SubscriptionStatus.active,
        nullable=False,
        index=True,
    )
    next_delivery_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    razorpay_subscription_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    paused_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="subscriptions")
    deliveries = relationship(
        "SubscriptionDelivery", back_populates="subscription", cascade="all, delete-orphan"
    )


class SubscriptionDelivery(Base, TimestampMixin):
    __tablename__ = "subscription_delivery"

    delivery_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    subscription_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("subscription.subscription_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    order_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("order.order_id"), nullable=True
    )
    scheduled_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[SubscriptionDeliveryStatus] = mapped_column(
        PG_ENUM(SubscriptionDeliveryStatus, name="subscription_delivery_status"),
        default=SubscriptionDeliveryStatus.pending,
        nullable=False,
    )

    subscription = relationship("Subscription", back_populates="deliveries")
    order = relationship("Order")


# ====================================================================
# Community Bundles
# ====================================================================
class CommunityBundle(Base, TimestampMixin):
    __tablename__ = "community_bundle"

    community_bundle_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    cook_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("user.user_id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    cooking_instructions: Mapped[str | None] = mapped_column(Text, nullable=True)
    qc_status: Mapped[CommunityBundleQCStatus] = mapped_column(
        PG_ENUM(CommunityBundleQCStatus, name="community_bundle_qc_status"),
        default=CommunityBundleQCStatus.pending,
        nullable=False,
        index=True,
    )
    approved_by: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=True
    )
    commission_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=Decimal("10.00"), nullable=False)
    is_listed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    cook = relationship("User", back_populates="community_bundles", foreign_keys=[cook_id])
    approver = relationship("User", foreign_keys=[approved_by])
    ingredients = relationship(
        "CommunityBundleIngredient", back_populates="community_bundle", cascade="all, delete-orphan"
    )


class CommunityBundleIngredient(Base, TimestampMixin):
    __tablename__ = "community_bundle_ingredient"

    community_bundle_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("community_bundle.community_bundle_id", ondelete="CASCADE"),
        primary_key=True,
    )
    ingredient_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("ingredient.ingredient_id", ondelete="CASCADE"), primary_key=True
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(10, 3), nullable=False)
    unit: Mapped[str] = mapped_column(String(20), nullable=False)

    community_bundle = relationship("CommunityBundle", back_populates="ingredients")
    ingredient = relationship("Ingredient")


# ====================================================================
# Cart
# ====================================================================
class Cart(Base, TimestampMixin):
    __tablename__ = "cart"

    cart_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("user.user_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    user = relationship("User", back_populates="cart")
    items = relationship("CartItem", back_populates="cart", cascade="all, delete-orphan")


class CartItem(Base, TimestampMixin):
    __tablename__ = "cart_item"
    __table_args__ = (
        CheckConstraint(
            "(bundle_id IS NOT NULL)::int + (community_bundle_id IS NOT NULL)::int = 1",
            name="ck_cart_item_one_bundle_kind",
        ),
    )

    cart_item_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    cart_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("cart.cart_id", ondelete="CASCADE"), nullable=False, index=True
    )
    bundle_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("bundle.bundle_id"), nullable=True
    )
    community_bundle_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("community_bundle.community_bundle_id"), nullable=True
    )
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    cart = relationship("Cart", back_populates="items")
    bundle = relationship("Bundle")
    community_bundle = relationship("CommunityBundle")


# ====================================================================
# Orders, Payments, Shipments
# ====================================================================
class Order(Base, TimestampMixin):
    __tablename__ = "order"

    order_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=False, index=True
    )
    address_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("address.address_id"), nullable=False
    )
    subtotal: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    tax: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    delivery_fee: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    discount: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=Decimal("0.00"), nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[OrderStatus] = mapped_column(
        PG_ENUM(OrderStatus, name="order_status"),
        default=OrderStatus.pending,
        nullable=False,
        index=True,
    )
    placed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    user = relationship("User", back_populates="orders")
    address = relationship("Address")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")
    payment = relationship("Payment", back_populates="order", uselist=False, cascade="all, delete-orphan")
    shipment = relationship("Shipment", back_populates="order", uselist=False, cascade="all, delete-orphan")


class OrderItem(Base, TimestampMixin):
    __tablename__ = "order_item"
    __table_args__ = (
        CheckConstraint(
            "(bundle_id IS NOT NULL)::int + (community_bundle_id IS NOT NULL)::int = 1",
            name="ck_order_item_one_bundle_kind",
        ),
    )

    order_item_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    order_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("order.order_id", ondelete="CASCADE"), nullable=False, index=True
    )
    bundle_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("bundle.bundle_id"), nullable=True
    )
    community_bundle_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("community_bundle.community_bundle_id"), nullable=True
    )
    quantity: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    order = relationship("Order", back_populates="items")
    bundle = relationship("Bundle")
    community_bundle = relationship("CommunityBundle")


class Payment(Base, TimestampMixin):
    __tablename__ = "payment"

    payment_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    order_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("order.order_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    razorpay_payment_id: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    razorpay_order_id: Mapped[str | None] = mapped_column(String(120), nullable=True, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[PaymentStatus] = mapped_column(
        PG_ENUM(PaymentStatus, name="payment_status"),
        default=PaymentStatus.created,
        nullable=False,
    )
    method: Mapped[str | None] = mapped_column(String(30), nullable=True)

    order = relationship("Order", back_populates="payment")


class Shipment(Base, TimestampMixin):
    __tablename__ = "shipment"

    shipment_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    order_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("order.order_id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    shiprocket_awb: Mapped[str | None] = mapped_column(String(60), nullable=True, index=True)
    courier: Mapped[str | None] = mapped_column(String(60), nullable=True)
    status: Mapped[ShipmentStatus] = mapped_column(
        PG_ENUM(ShipmentStatus, name="shipment_status"),
        default=ShipmentStatus.created,
        nullable=False,
    )
    tracking_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    estimated_delivery: Mapped[date | None] = mapped_column(Date, nullable=True)

    order = relationship("Order", back_populates="shipment")


# ====================================================================
# Reviews & Leftover Suggestions
# ====================================================================
class Review(Base, TimestampMixin):
    __tablename__ = "review"
    __table_args__ = (
        CheckConstraint("rating BETWEEN 1 AND 5", name="ck_review_rating_range"),
        CheckConstraint(
            "(bundle_id IS NOT NULL)::int + (community_bundle_id IS NOT NULL)::int = 1",
            name="ck_review_one_bundle_kind",
        ),
    )

    review_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("user.user_id", ondelete="CASCADE"), nullable=False, index=True
    )
    bundle_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("bundle.bundle_id"), nullable=True
    )
    community_bundle_id: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("community_bundle.community_bundle_id"), nullable=True
    )
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    user = relationship("User", back_populates="reviews")
    bundle = relationship("Bundle")
    community_bundle = relationship("CommunityBundle")


class LeftoverSuggestion(Base, TimestampMixin):
    __tablename__ = "leftover_suggestion"

    suggestion_id: Mapped[UUID] = mapped_column(PG_UUID(as_uuid=True), primary_key=True, default=uuid4)
    recipe_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("recipe.recipe_id", ondelete="CASCADE"), nullable=False, index=True
    )
    next_recipe_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), ForeignKey("recipe.recipe_id", ondelete="CASCADE"), nullable=False
    )
    leftover_ingredients: Mapped[list[str]] = mapped_column(
        ARRAY(String(120)), default=list, server_default="{}"
    )

    recipe = relationship("Recipe", foreign_keys=[recipe_id])
    next_recipe = relationship("Recipe", foreign_keys=[next_recipe_id])
