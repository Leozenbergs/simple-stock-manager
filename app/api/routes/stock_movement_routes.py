from __future__ import annotations

import uuid
from http import HTTPStatus

from fastapi import APIRouter

from app.api.dependencies import StockMovementServiceDep
from app.schemas.stock_movement import StockMovementCreate, StockMovementResponse

router = APIRouter(prefix="/movements", tags=["Movimentações de Estoque"])


@router.get("", response_model=list[StockMovementResponse])
async def list_movements(service: StockMovementServiceDep):
    items = await service.get_all()
    return [StockMovementResponse.model_validate(i) for i in items]


@router.get("/product/{product_id}", response_model=list[StockMovementResponse])
async def list_movements_by_product(service: StockMovementServiceDep, product_id: uuid.UUID):
    items = await service.get_by_product_id(product_id)
    return [StockMovementResponse.model_validate(i) for i in items]


@router.post("", response_model=StockMovementResponse, status_code=HTTPStatus.CREATED)
async def create_movement(service: StockMovementServiceDep, payload: StockMovementCreate):
    movement = await service.register_movement(
        product_id=payload.product_id,
        movement_type=payload.movement_type,
        quantity=payload.quantity,
        reason=payload.reason,
    )
    return StockMovementResponse.model_validate(movement)
