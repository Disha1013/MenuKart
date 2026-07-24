from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin, auth, bundles, cooks, health_packs, ingredients,
    orders, recipes, stores, subscriptions, suppliers,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router)
api_router.include_router(ingredients.router)
api_router.include_router(suppliers.router)
api_router.include_router(recipes.router)
api_router.include_router(bundles.router)
api_router.include_router(stores.router)
api_router.include_router(orders.router)
api_router.include_router(health_packs.router)
api_router.include_router(subscriptions.router)
api_router.include_router(cooks.router)
api_router.include_router(admin.router)


@api_router.get("/ping")
async def ping() -> dict[str, str]:
    return {"message": "pong"}
