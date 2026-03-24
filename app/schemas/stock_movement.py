import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.stock_movement import MovementType


class StockMovementCreate(BaseModel):
    product_id: uuid.UUID
    movement_type: MovementType
    quantity: int = Field(..., gt=0)
    reason: Optional[str] = Field(None, max_length=500)


class StockMovementResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product_id: uuid.UUID
    movement_type: MovementType
    quantity: int
    reason: Optional[str]
    created_at: datetime
