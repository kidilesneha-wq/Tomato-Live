
from datetime import datetime
from pydantic import BaseModel, Field


class OrderStatusUpdate(BaseModel):
    status: str = Field(
        ...,
        min_length=3,
        max_length=30
    )


class OrderHistoryResponse(BaseModel):
    id: int
    order_id: int
    old_status: str
    new_status: str
    changed_by: int | None
    created_at: datetime

    class Config:
        from_attributes = True
