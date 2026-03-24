from __future__ import annotations

import uuid
from abc import abstractmethod

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.stock_movement import MovementType, StockMovement
from app.repositories.base import CrudRepository
from app.repositories.sqlalchemy_repository import SQLAlchemyRepository


class StockMovementRepositoryInterface(CrudRepository[StockMovement]):
    @abstractmethod
    async def get_by_product_id(self, product_id: uuid.UUID) -> list[StockMovement]: ...

    @abstractmethod
    async def get_by_type(self, movement_type: MovementType) -> list[StockMovement]: ...


class StockMovementRepository(SQLAlchemyRepository, StockMovementRepositoryInterface):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, StockMovement)

    async def get_by_product_id(self, product_id: uuid.UUID) -> list[StockMovement]:
        stmt = select(StockMovement).where(StockMovement.product_id == product_id)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_type(self, movement_type: MovementType) -> list[StockMovement]:
        stmt = select(StockMovement).where(StockMovement.movement_type == movement_type)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())
