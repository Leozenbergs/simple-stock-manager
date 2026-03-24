from __future__ import annotations

import uuid
from http import HTTPStatus

from fastapi import APIRouter, Query

from app.api.dependencies import ProductServiceDep
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate

router = APIRouter(prefix="/products", tags=["Produtos"])


@router.get("", response_model=PaginatedResponse[ProductResponse])
async def list_products(
    service: ProductServiceDep,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
):
    items = await service.get_all(skip, limit)
    return PaginatedResponse(
        items=[ProductResponse.model_validate(i) for i in items],
        total=len(items),
        skip=skip,
        limit=limit,
    )


@router.get("/low-stock", response_model=list[ProductResponse])
async def list_low_stock(service: ProductServiceDep):
    products = await service.get_low_stock()
    return [ProductResponse.model_validate(p) for p in products]


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(service: ProductServiceDep, product_id: uuid.UUID):
    product = await service.get_by_id(product_id)
    return ProductResponse.model_validate(product)


@router.post("", response_model=ProductResponse, status_code=HTTPStatus.CREATED)
async def create_product(service: ProductServiceDep, payload: ProductCreate):
    product = await service.create(
        name=payload.name,
        sku=payload.sku,
        price=payload.price,
        category_id=payload.category_id,
        description=payload.description,
        quantity=payload.quantity,
        min_quantity=payload.min_quantity,
    )
    return ProductResponse.model_validate(product)


@router.patch("/{product_id}", response_model=ProductResponse)
async def update_product(
    service: ProductServiceDep, product_id: uuid.UUID, payload: ProductUpdate
):
    product = await service.update(
        product_id=product_id,
        name=payload.name,
        sku=payload.sku,
        price=payload.price,
        description=payload.description,
        min_quantity=payload.min_quantity,
        category_id=payload.category_id,
    )
    return ProductResponse.model_validate(product)


@router.delete("/{product_id}", response_model=MessageResponse)
async def delete_product(service: ProductServiceDep, product_id: uuid.UUID):
    await service.delete(product_id)
    return MessageResponse(message="Produto removido com sucesso")
