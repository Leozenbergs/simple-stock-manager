from __future__ import annotations

from abc import abstractmethod

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category
from app.repositories.base import CrudRepository
from app.repositories.sqlalchemy_repository import SQLAlchemyRepository


class CategoryRepositoryInterface(CrudRepository[Category]):
    @abstractmethod
    async def get_by_name(self, name: str) -> Category | None: ...


class CategoryRepository(SQLAlchemyRepository, CategoryRepositoryInterface):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Category)

    async def get_by_name(self, name: str) -> Category | None:
        from sqlalchemy import select

        stmt = select(Category).where(Category.name == name)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none()
