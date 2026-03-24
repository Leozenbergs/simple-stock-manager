from __future__ import annotations

from abc import abstractmethod

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.repositories.base import CrudRepository
from app.repositories.sqlalchemy_repository import SQLAlchemyRepository


class ProductRepositoryInterface(CrudRepository[Product]):
    @abstractmethod
    async def get_by_sku(self, sku: str) -> Product | None: ...

    @abstractmethod
    async def get_low_stock(self) -> list[Product]: ...


class ProductRepository(SQLAlchemyRepository, ProductRepositoryInterface):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Product)

    async def get_by_sku(self, sku: str) -> Product | None:
        stmt = select(Product).where(Product.sku == sku)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_low_stock(self) -> list[Product]:
        stmt = select(Product).where(Product.quantity <= Product.min_quantity)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())
