from __future__ import annotations

from fastapi import APIRouter

from app.api.routes.category_routes import router as category_router
from app.api.routes.product_routes import router as product_router
from app.api.routes.stock_movement_routes import router as movement_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(category_router)
api_router.include_router(product_router)
api_router.include_router(movement_router)
