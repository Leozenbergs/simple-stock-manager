from __future__ import annotations

import uuid

from app.core.exceptions import ConflictException, NotFoundException
from app.models.product import Product
from app.repositories.product_repository import ProductRepositoryInterface


class ProductService:
    def __init__(self, repository: ProductRepositoryInterface) -> None:
        self._repository = repository

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[Product]:
        return await self._repository.get_all(skip, limit)

    async def get_by_id(self, product_id: uuid.UUID) -> Product:
        product = await self._repository.get_by_id(product_id)
        if not product:
            raise NotFoundException("Produto", str(product_id))
        return product

    async def get_low_stock(self) -> list[Product]:
        return await self._repository.get_low_stock()

    async def create(
        self,
        name: str,
        sku: str,
        price: float,
        category_id: uuid.UUID,
        description: str | None = None,
        quantity: int = 0,
        min_quantity: int = 0,
    ) -> Product:
        existing = await self._repository.get_by_sku(sku)
        if existing:
            raise ConflictException(f"Produto com SKU '{sku}' já existe")
        product = Product(
            name=name,
            sku=sku,
            price=price,
            category_id=category_id,
            description=description,
            quantity=quantity,
            min_quantity=min_quantity,
        )
        return await self._repository.create(product)

    async def update(
        self,
        product_id: uuid.UUID,
        name: str | None = None,
        sku: str | None = None,
        price: float | None = None,
        description: str | None = None,
        min_quantity: int | None = None,
        category_id: uuid.UUID | None = None,
    ) -> Product:
        product = await self.get_by_id(product_id)
        if sku and sku != product.sku:
            existing = await self._repository.get_by_sku(sku)
            if existing:
                raise ConflictException(f"Produto com SKU '{sku}' já existe")
            product.sku = sku
        if name is not None:
            product.name = name
        if price is not None:
            product.price = price
        if description is not None:
            product.description = description
        if min_quantity is not None:
            product.min_quantity = min_quantity
        if category_id is not None:
            product.category_id = category_id
        return await self._repository.update(product)

    async def delete(self, product_id: uuid.UUID) -> None:
        await self.get_by_id(product_id)
        await self._repository.delete(product_id)
