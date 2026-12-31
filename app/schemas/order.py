from pydantic import BaseModel, Field


class OrderCreate(BaseModel):
    restaurant_id: int = Field(..., gt=0)
    delivery_address: str = Field(..., min_length=5, max_length=255)
    delivery_latitude: float = Field(..., ge=-90, le=90)
    delivery_longitude: float = Field(..., ge=-180, le=180)
    total_amount: float = Field(..., gt=0)


class OrderResponse(BaseModel):
    id: int
    customer_id: int
    restaurant_id: int
    rider_id: int | None
    status: str
    delivery_address: str
    total_amount: float

    class Config:
        from_attributes = True
        