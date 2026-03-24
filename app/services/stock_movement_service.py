from __future__ import annotations

import uuid

from app.core.exceptions import InsufficientStockException, NotFoundException
from app.models.stock_movement import MovementType, StockMovement
from app.repositories.product_repository import ProductRepositoryInterface
from app.repositories.stock_movement_repository import StockMovementRepositoryInterface


class StockMovementService:
    def __init__(
        self,
        movement_repository: StockMovementRepositoryInterface,
        product_repository: ProductRepositoryInterface,
    ) -> None:
        self._movement_repository = movement_repository
        self._product_repository = product_repository

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[StockMovement]:
        return await self._movement_repository.get_all(skip, limit)

    async def get_by_product_id(self, product_id: uuid.UUID) -> list[StockMovement]:
        return await self._movement_repository.get_by_product_id(product_id)

    async def register_movement(
        self,
        product_id: uuid.UUID,
        movement_type: MovementType,
        quantity: int,
        reason: str | None = None,
    ) -> StockMovement:
        product = await self._product_repository.get_by_id(product_id)
        if not product:
            raise NotFoundException("Produto", str(product_id))

        if movement_type == MovementType.OUTBOUND:
            if product.quantity < quantity:
                raise InsufficientStockException(product.name, product.quantity, quantity)
            product.quantity -= quantity
        elif movement_type == MovementType.INBOUND:
            product.quantity += quantity
        elif movement_type == MovementType.ADJUSTMENT:
            product.quantity = quantity

        await self._product_repository.update(product)

        movement = StockMovement(
            product_id=product_id,
            movement_type=movement_type,
            quantity=quantity,
            reason=reason,
        )
        return await self._movement_repository.create(movement)
