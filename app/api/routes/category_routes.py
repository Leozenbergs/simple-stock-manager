from __future__ import annotations

import uuid
from http import HTTPStatus

from fastapi import APIRouter, Query

from app.api.dependencies import CategoryServiceDep
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from app.schemas.common import MessageResponse, PaginatedResponse

router = APIRouter(prefix="/categories", tags=["Categorias"])


@router.get("", response_model=PaginatedResponse[CategoryResponse])
async def list_categories(
    service: CategoryServiceDep,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
):
    items = await service.get_all(skip, limit)
    return PaginatedResponse(
        items=[CategoryResponse.model_validate(i) for i in items],
        total=len(items),
        skip=skip,
        limit=limit,
    )


@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(service: CategoryServiceDep, category_id: uuid.UUID):
    category = await service.get_by_id(category_id)
    return CategoryResponse.model_validate(category)


@router.post("", response_model=CategoryResponse, status_code=HTTPStatus.CREATED)
async def create_category(service: CategoryServiceDep, payload: CategoryCreate):
    category = await service.create(name=payload.name, description=payload.description)
    return CategoryResponse.model_validate(category)


@router.patch("/{category_id}", response_model=CategoryResponse)
async def update_category(
    service: CategoryServiceDep, category_id: uuid.UUID, payload: CategoryUpdate
):
    category = await service.update(
        category_id=category_id, name=payload.name, description=payload.description
    )
    return CategoryResponse.model_validate(category)


@router.delete("/{category_id}", response_model=MessageResponse)
async def delete_category(service: CategoryServiceDep, category_id: uuid.UUID):
    await service.delete(category_id)
    return MessageResponse(message="Categoria removida com sucesso")
