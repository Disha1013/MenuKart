"""Seed realistic suppliers and reassign ingredient-supplier links by category.

Replaces the single "Local Bazaar Suppliers" placeholder with 7 real-looking
Indian suppliers, each covering a logical ingredient category group.

Run:
    python -m scripts.seed_suppliers
"""
import asyncio
from decimal import Decimal

from sqlalchemy import delete, select

from app.db.session import AsyncSessionLocal
from app.models import Bundle, BundleItem, Ingredient, Supplier, SupplierIngredient


SUPPLIERS = [
    {
        "name": "FreshMandi Direct",
        "city": "Bengaluru",
        "state": "Karnataka",
        "contact_email": "orders@freshmandi.in",
        "contact_phone": "+91-80-41234567",
        "categories": {"vegetable", "aromatic", "garnish"},
        "price_factor": 1.0,
    },
    {
        "name": "AgroGrain Wholesale",
        "city": "Mumbai",
        "state": "Maharashtra",
        "contact_email": "supply@agrograin.com",
        "contact_phone": "+91-22-26543210",
        "categories": {"grain", "dal"},
        "price_factor": 0.95,
    },
    {
        "name": "SpiceRoute Traders",
        "city": "Chennai",
        "state": "Tamil Nadu",
        "contact_email": "info@spiceroute.co.in",
        "contact_phone": "+91-44-28761234",
        "categories": {"spice", "sweetener"},
        "price_factor": 1.05,
    },
    {
        "name": "DairyFresh Co-op",
        "city": "Pune",
        "state": "Maharashtra",
        "contact_email": "dairy@dairyfresh.in",
        "contact_phone": "+91-20-27654321",
        "categories": {"dairy"},
        "price_factor": 1.0,
    },
    {
        "name": "NutriNuts Suppliers",
        "city": "Hyderabad",
        "state": "Telangana",
        "contact_email": "sales@nutrinuts.com",
        "contact_phone": "+91-40-23456789",
        "categories": {"nut", "oil"},
        "price_factor": 1.02,
    },
    {
        "name": "Prime Meat & Poultry",
        "city": "Delhi",
        "state": "Delhi",
        "contact_email": "orders@primemeat.in",
        "contact_phone": "+91-11-45678901",
        "categories": {"meat"},
        "price_factor": 1.0,
    },
    {
        "name": "BakeryMart Supplies",
        "city": "Kolkata",
        "state": "West Bengal",
        "contact_email": "contact@bakerymart.co.in",
        "contact_phone": "+91-33-22345678",
        "categories": {"bakery", "snack"},
        "price_factor": 0.98,
    },
]

# Secondary suppliers for price comparison (covers all categories at a slight premium)
SECONDARY_SUPPLIER = {
    "name": "QuickDeliver Wholesale",
    "city": "Bengaluru",
    "state": "Karnataka",
    "contact_email": "bulk@quickdeliver.in",
    "contact_phone": "+91-80-98765432",
    "price_factor": 1.12,
}


async def main():
    async with AsyncSessionLocal() as db:
        print("Seeding suppliers...")

        # Clear bundles first (bundle_item.supplier_id FK blocks supplier delete)
        await db.execute(delete(BundleItem))
        await db.execute(delete(Bundle))
        # Remove old generic supplier links and supplier
        await db.execute(delete(SupplierIngredient))
        old = (await db.execute(
            select(Supplier).where(Supplier.name == "Local Bazaar Suppliers")
        )).scalar_one_or_none()
        if old:
            await db.delete(old)
        await db.flush()

        # Create primary suppliers
        supplier_objs = {}
        for s in SUPPLIERS:
            existing = (await db.execute(
                select(Supplier).where(Supplier.name == s["name"])
            )).scalar_one_or_none()
            if existing is None:
                existing = Supplier(
                    name=s["name"],
                    city=s["city"],
                    state=s["state"],
                    contact_email=s["contact_email"],
                    contact_phone=s["contact_phone"],
                )
                db.add(existing)
                await db.flush()
            supplier_objs[s["name"]] = (existing, s["categories"], Decimal(str(s["price_factor"])))

        # Create secondary supplier
        sec = (await db.execute(
            select(Supplier).where(Supplier.name == SECONDARY_SUPPLIER["name"])
        )).scalar_one_or_none()
        if sec is None:
            sec = Supplier(
                name=SECONDARY_SUPPLIER["name"],
                city=SECONDARY_SUPPLIER["city"],
                state=SECONDARY_SUPPLIER["state"],
                contact_email=SECONDARY_SUPPLIER["contact_email"],
                contact_phone=SECONDARY_SUPPLIER["contact_phone"],
            )
            db.add(sec)
            await db.flush()
        sec_factor = Decimal(str(SECONDARY_SUPPLIER["price_factor"]))

        # Load all ingredients
        ingredients = (await db.execute(select(Ingredient))).scalars().all()
        print(f"  Linking {len(ingredients)} ingredients to suppliers...")

        linked = 0
        unmatched = []
        for ing in ingredients:
            primary = None
            for name, (sup_obj, cats, factor) in supplier_objs.items():
                if ing.category in cats:
                    primary = (sup_obj, factor)
                    break

            if primary is None:
                unmatched.append(ing.name)
                # Fall back to QuickDeliver
                db.add(SupplierIngredient(
                    supplier_id=sec.supplier_id,
                    ingredient_id=ing.ingredient_id,
                    price_per_unit=(ing.base_price_per_unit * sec_factor).quantize(Decimal("0.01")),
                    lead_time_days=2,
                    is_preferred=True,
                ))
                linked += 1
                continue

            sup_obj, factor = primary
            db.add(SupplierIngredient(
                supplier_id=sup_obj.supplier_id,
                ingredient_id=ing.ingredient_id,
                price_per_unit=(ing.base_price_per_unit * factor).quantize(Decimal("0.01")),
                lead_time_days=1,
                is_preferred=True,
            ))
            # Add QuickDeliver as secondary option for all ingredients
            db.add(SupplierIngredient(
                supplier_id=sec.supplier_id,
                ingredient_id=ing.ingredient_id,
                price_per_unit=(ing.base_price_per_unit * sec_factor).quantize(Decimal("0.01")),
                lead_time_days=2,
                is_preferred=False,
            ))
            linked += 1

        await db.commit()

        if unmatched:
            print(f"  Unmatched categories (fell back to QuickDeliver): {set(unmatched)}")
        print(f"  Done. {linked} ingredients linked across {len(SUPPLIERS) + 1} suppliers.")


if __name__ == "__main__":
    asyncio.run(main())
