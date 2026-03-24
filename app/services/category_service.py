from __future__ import annotations

import uuid

from app.core.exceptions import ConflictException, NotFoundException
from app.models.category import Category
from app.repositories.category_repository import CategoryRepositoryInterface


class CategoryService:
    def __init__(self, repository: CategoryRepositoryInterface) -> None:
        self._repository = repository

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Category]:
        return await self._repository.get_all(skip, limit)

    async def get_by_id(self, category_id: uuid.UUID) -> Category:
        category = await self._repository.get_by_id(category_id)
        if not category:
            raise NotFoundException("Categoria", str(category_id))
        return category

    async def create(self, name: str, description: str | None = None) -> Category:
        existing = await self._repository.get_by_name(name)
        if existing:
            raise ConflictException(f"Categoria '{name}' já existe")
        category = Category(name=name, description=description)
        return await self._repository.create(category)

    async def update(
        self, category_id: uuid.UUID, name: str | None = None, description: str | None = None
    ) -> Category:
        category = await self.get_by_id(category_id)
        if name and name != category.name:
            existing = await self._repository.get_by_name(name)
            if existing:
                raise ConflictException(f"Categoria '{name}' já existe")
            category.name = name
        if description is not None:
            category.description = description
        return await self._repository.update(category)

    async def delete(self, category_id: uuid.UUID) -> None:
        await self.get_by_id(category_id)
        await self._repository.delete(category_id)
