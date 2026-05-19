# MenuKart — Entity Relationship Diagram (ERD)

**Database:** PostgreSQL
**Naming convention:** snake_case, singular table names for entities, plural for join tables
**Primary keys:** `<entity>_id` (UUID v4)
**Timestamps:** every table has `created_at`, `updated_at` (TIMESTAMPTZ)

---

## 1. Entity Diagram (Mermaid)

```mermaid
erDiagram
    USER ||--o{ ADDRESS : has
    USER ||--o{ ORDER : places
    USER ||--o{ SUBSCRIPTION : subscribes
    USER ||--o{ COMMUNITY_BUNDLE : creates
    USER ||--o{ REVIEW : writes
    USER ||--o{ CART : owns

    RECIPE ||--o{ RECIPE_INGREDIENT : contains
    INGREDIENT ||--o{ RECIPE_INGREDIENT : "used in"
    INGREDIENT ||--o{ SUPPLIER_INGREDIENT : "sourced from"
    SUPPLIER ||--o{ SUPPLIER_INGREDIENT : supplies

    RECIPE ||--o{ BUNDLE : "scaled into"
    BUNDLE ||--o{ BUNDLE_ITEM : contains
    INGREDIENT ||--o{ BUNDLE_ITEM : "is item"

    HEALTH_PACK ||--o{ HEALTH_PACK_RECIPE : includes
    RECIPE ||--o{ HEALTH_PACK_RECIPE : "part of"
    DIETICIAN ||--o{ HEALTH_PACK : certifies

    ORDER ||--o{ ORDER_ITEM : "line items"
    BUNDLE ||--o{ ORDER_ITEM : "ordered as"
    ORDER ||--|| PAYMENT : "paid by"
    ORDER ||--|| SHIPMENT : "shipped via"

    SUBSCRIPTION ||--o{ SUBSCRIPTION_DELIVERY : generates
    SUBSCRIPTION_DELIVERY ||--|| ORDER : creates

    COMMUNITY_BUNDLE ||--o{ COMMUNITY_BUNDLE_INGREDIENT : contains
    INGREDIENT ||--o{ COMMUNITY_BUNDLE_INGREDIENT : "used in"

    CART ||--o{ CART_ITEM : holds
    BUNDLE ||--o{ CART_ITEM : "added as"

    BUNDLE ||--o{ REVIEW : "reviewed by"
```

---

## 2. Core Entities

### 2.1 `user`
| Column | Type | Notes |
|--------|------|-------|
| user_id | UUID PK | |
| name | VARCHAR(120) | |
| email | VARCHAR(180) UNIQUE | |
| phone | VARCHAR(20) UNIQUE | |
| password_hash | TEXT | bcrypt/argon2 |
| dietary_prefs | TEXT[] | {veg, vegan, jain, halal} |
| health_conditions | TEXT[] | {diabetes, kidney, ...} |
| role | ENUM | customer, cook, dietician, admin |
| is_verified | BOOLEAN | OTP-verified |
| is_active | BOOLEAN | |
| created_at, updated_at | TIMESTAMPTZ | |

### 2.2 `address`
| Column | Type | Notes |
|--------|------|-------|
| address_id | UUID PK | |
| user_id | UUID FK → user | |
| line1, line2, city, state, pincode, country | VARCHAR | |
| geo | JSONB | {lat, lng} |
| is_default | BOOLEAN | |

### 2.3 `recipe`
| Column | Type | Notes |
|--------|------|-------|
| recipe_id | UUID PK | |
| name | VARCHAR(200) | |
| slug | VARCHAR(220) UNIQUE | |
| cuisine | VARCHAR(60) | |
| description | TEXT | |
| servings_base | INT | usually 4 |
| calories_per_serving | INT | |
| prep_time_mins | INT | |
| cook_time_mins | INT | |
| dietary_tags | TEXT[] | {veg, vegan, jain, halal, gluten-free} |
| skillsdrome_video_url | TEXT | external link |
| image_url | TEXT | GCS object |
| is_active | BOOLEAN | |

### 2.4 `ingredient`
| Column | Type | Notes |
|--------|------|-------|
| ingredient_id | UUID PK | |
| name | VARCHAR(120) UNIQUE | |
| category | VARCHAR(60) | grain, spice, dairy, meat, vegetable... |
| unit | VARCHAR(20) | g, ml, piece |
| base_price_per_unit | NUMERIC(10,2) | |
| allergens | TEXT[] | |
| is_perishable | BOOLEAN | |

### 2.5 `recipe_ingredient` (join)
| Column | Type | Notes |
|--------|------|-------|
| recipe_id | UUID FK | composite PK |
| ingredient_id | UUID FK | composite PK |
| quantity_per_base_serving | NUMERIC(10,3) | scales with serving size |
| is_optional | BOOLEAN | |
| notes | TEXT | "finely chopped", "soaked" |

### 2.6 `bundle`
A bundle is a recipe scaled to a specific serving size (e.g. *Biryani × 4*). Generated on the fly or cached.

| Column | Type | Notes |
|--------|------|-------|
| bundle_id | UUID PK | |
| recipe_id | UUID FK | |
| servings | INT | 2, 4, 6, 10 |
| total_calories | INT | servings × calories_per_serving |
| total_price | NUMERIC(10,2) | calculated from ingredients |
| qr_code_url | TEXT | encodes skillsdrome video |
| is_active | BOOLEAN | |

### 2.7 `bundle_item`
| Column | Type | Notes |
|--------|------|-------|
| bundle_item_id | UUID PK | |
| bundle_id | UUID FK | |
| ingredient_id | UUID FK | |
| quantity | NUMERIC(10,3) | final scaled qty |
| unit | VARCHAR(20) | |
| supplier_id | UUID FK → supplier | source traceability |

### 2.8 `supplier`
| Column | Type | Notes |
|--------|------|-------|
| supplier_id | UUID PK | |
| name | VARCHAR(150) | |
| city | VARCHAR(60) | |
| contact_email, contact_phone | VARCHAR | |
| is_active | BOOLEAN | |

### 2.9 `supplier_ingredient` (join)
| Column | Type | Notes |
|--------|------|-------|
| supplier_id | UUID FK | composite PK |
| ingredient_id | UUID FK | composite PK |
| price_per_unit | NUMERIC(10,2) | |
| lead_time_days | INT | |
| is_preferred | BOOLEAN | |

### 2.10 `health_pack`
| Column | Type | Notes |
|--------|------|-------|
| health_pack_id | UUID PK | |
| name | VARCHAR(150) | |
| condition | ENUM | diabetes, kidney, cancer, obesity, pregnancy |
| description | TEXT | |
| dietician_id | UUID FK → user (role=dietician) | |
| certified_at | TIMESTAMPTZ | |
| price | NUMERIC(10,2) | |
| is_active | BOOLEAN | |

### 2.11 `health_pack_recipe` (join)
| Column | Type | Notes |
|--------|------|-------|
| health_pack_id | UUID FK | composite PK |
| recipe_id | UUID FK | composite PK |
| day_of_plan | INT | 1..7 for weekly plans |

### 2.12 `subscription`
| Column | Type | Notes |
|--------|------|-------|
| subscription_id | UUID PK | |
| user_id | UUID FK | |
| plan_type | ENUM | weekly, monthly |
| status | ENUM | active, paused, cancelled |
| next_delivery_date | DATE | |
| razorpay_subscription_id | VARCHAR(120) | |
| started_at, paused_at, cancelled_at | TIMESTAMPTZ | |

### 2.13 `subscription_delivery`
| Column | Type | Notes |
|--------|------|-------|
| delivery_id | UUID PK | |
| subscription_id | UUID FK | |
| order_id | UUID FK → order | |
| scheduled_date | DATE | |
| status | ENUM | pending, dispatched, delivered, skipped |

### 2.14 `community_bundle`
| Column | Type | Notes |
|--------|------|-------|
| community_bundle_id | UUID PK | |
| cook_id | UUID FK → user (role=cook) | |
| name | VARCHAR(200) | |
| description | TEXT | |
| price | NUMERIC(10,2) | set by cook |
| cooking_instructions | TEXT | |
| qc_status | ENUM | pending, approved, rejected |
| approved_by | UUID FK → user (admin) | |
| commission_pct | NUMERIC(5,2) | default 10.00 |
| is_listed | BOOLEAN | |

### 2.15 `community_bundle_ingredient` (join)
| Column | Type | Notes |
|--------|------|-------|
| community_bundle_id | UUID FK | composite PK |
| ingredient_id | UUID FK | composite PK |
| quantity | NUMERIC(10,3) | |
| unit | VARCHAR(20) | |

### 2.16 `cart` + `cart_item`
| Column | Type | Notes |
|--------|------|-------|
| cart_id | UUID PK | |
| user_id | UUID FK | unique active cart per user |

| cart_item_id | UUID PK | |
| cart_id | UUID FK | |
| bundle_id | UUID FK (nullable) | |
| community_bundle_id | UUID FK (nullable) | |
| quantity | INT | |

### 2.17 `order` + `order_item`
| Column | Type | Notes |
|--------|------|-------|
| order_id | UUID PK | |
| user_id | UUID FK | |
| address_id | UUID FK | |
| subtotal, tax, delivery_fee, discount, total | NUMERIC(10,2) | |
| status | ENUM | pending, paid, packed, shipped, delivered, cancelled, refunded |
| placed_at | TIMESTAMPTZ | |

| order_item_id | UUID PK | |
| order_id | UUID FK | |
| bundle_id / community_bundle_id | UUID FK (nullable) | one is non-null |
| quantity | INT | |
| unit_price, line_total | NUMERIC(10,2) | snapshotted at purchase |

### 2.18 `payment`
| Column | Type | Notes |
|--------|------|-------|
| payment_id | UUID PK | |
| order_id | UUID FK UNIQUE | |
| razorpay_payment_id | VARCHAR(120) | |
| razorpay_order_id | VARCHAR(120) | |
| amount | NUMERIC(10,2) | |
| status | ENUM | created, authorized, captured, failed, refunded |
| method | VARCHAR(30) | upi, card, netbanking |

### 2.19 `shipment`
| Column | Type | Notes |
|--------|------|-------|
| shipment_id | UUID PK | |
| order_id | UUID FK UNIQUE | |
| shiprocket_awb | VARCHAR(60) | |
| courier | VARCHAR(60) | |
| status | ENUM | created, manifested, in_transit, out_for_delivery, delivered, rto |
| tracking_url | TEXT | |
| estimated_delivery | DATE | |

### 2.20 `review`
| Column | Type | Notes |
|--------|------|-------|
| review_id | UUID PK | |
| user_id | UUID FK | |
| bundle_id / community_bundle_id | UUID FK (nullable) | |
| rating | INT (1–5) | |
| comment | TEXT | |

### 2.21 `leftover_suggestion`
| Column | Type | Notes |
|--------|------|-------|
| suggestion_id | UUID PK | |
| recipe_id | UUID FK | recipe that produced leftovers |
| next_recipe_id | UUID FK | suggested follow-up |
| leftover_ingredients | TEXT[] | which ingredients are reused |

---

## 3. Key Relationships at a Glance

- 1 `user` ↔ many `address`, `order`, `subscription`, `community_bundle`, `review`
- 1 `recipe` ↔ many `recipe_ingredient`; many `recipe_ingredient` ↔ 1 `ingredient`
- 1 `recipe` ↔ many `bundle` (one per serving size variant)
- 1 `bundle` ↔ many `bundle_item` (line-level ingredient with supplier)
- 1 `health_pack` ↔ many `recipe` via `health_pack_recipe`; certified by 1 `dietician` (`user.role='dietician'`)
- 1 `subscription` ↔ many `subscription_delivery` ↔ 1 `order`
- 1 `order` ↔ 1 `payment`, 1 `shipment`, many `order_item`

---

## 4. Indexing Strategy

| Index | Purpose |
|-------|---------|
| `recipe(slug)` UNIQUE | URL lookup |
| `recipe(cuisine, dietary_tags GIN)` | filter/search |
| `ingredient(name)` UNIQUE | dedupe |
| `bundle(recipe_id, servings)` UNIQUE | one bundle per recipe×serving |
| `order(user_id, placed_at DESC)` | order history |
| `subscription(user_id, status)` | active subs lookup |
| `health_pack(condition, is_active)` | catalog filter |

---

## 5. Data Volume Estimates (Year 1)

| Table | Expected rows |
|-------|---------------|
| user | 200,000 |
| recipe | 1,200 |
| ingredient | 2,500 |
| bundle | 4,800 (1,200 recipes × 4 serving sizes) |
| order | 1,500,000 |
| order_item | 6,000,000 |
| subscription | 30,000 |
