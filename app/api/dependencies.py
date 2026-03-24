from __future__ import annotations

from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing_extensions import Annotated

from app.core.database import get_session
from app.repositories.category_repository import CategoryRepository, CategoryRepositoryInterface
from app.repositories.product_repository import ProductRepository, ProductRepositoryInterface
from app.repositories.stock_movement_repository import (
    StockMovementRepository,
    StockMovementRepositoryInterface,
)
from app.services.category_service import CategoryService
from app.services.product_service import ProductService
from app.services.stock_movement_service import StockMovementService

SessionDep = Annotated[AsyncSession, Depends(get_session)]


async def get_category_repository(
    session: SessionDep,
) -> AsyncGenerator[CategoryRepositoryInterface, None]:
    yield CategoryRepository(session)


async def get_product_repository(
    session: SessionDep,
) -> AsyncGenerator[ProductRepositoryInterface, None]:
    yield ProductRepository(session)


async def get_movement_repository(
    session: SessionDep,
) -> AsyncGenerator[StockMovementRepositoryInterface, None]:
    yield StockMovementRepository(session)


async def get_category_service(
    repo: Annotated[CategoryRepositoryInterface, Depends(get_category_repository)],
) -> AsyncGenerator[CategoryService, None]:
    yield CategoryService(repo)


async def get_product_service(
    repo: Annotated[ProductRepositoryInterface, Depends(get_product_repository)],
) -> AsyncGenerator[ProductService, None]:
    yield ProductService(repo)


async def get_stock_movement_service(
    movement_repo: Annotated[
        StockMovementRepositoryInterface, Depends(get_movement_repository)
    ],
    product_repo: Annotated[ProductRepositoryInterface, Depends(get_product_repository)],
) -> AsyncGenerator[StockMovementService, None]:
    yield StockMovementService(movement_repo, product_repo)


CategoryServiceDep = Annotated[CategoryService, Depends(get_category_service)]
ProductServiceDep = Annotated[ProductService, Depends(get_product_service)]
StockMovementServiceDep = Annotated[StockMovementService, Depends(get_stock_movement_service)]
