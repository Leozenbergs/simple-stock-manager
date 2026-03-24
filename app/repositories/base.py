from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from typing import Generic, TypeVar

T = TypeVar("T")


class ReadRepository(ABC, Generic[T]):
    @abstractmethod
    async def get_by_id(self, entity_id: uuid.UUID) -> T | None: ...

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> list[T]: ...

    @abstractmethod
    async def count(self) -> int: ...


class WriteRepository(ABC, Generic[T]):
    @abstractmethod
    async def create(self, entity: T) -> T: ...

    @abstractmethod
    async def update(self, entity: T) -> T: ...

    @abstractmethod
    async def delete(self, entity_id: uuid.UUID) -> None: ...


class CrudRepository(ReadRepository[T], WriteRepository[T], ABC):
    pass
