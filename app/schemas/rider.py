from pydantic import BaseModel, Field


class RiderCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=10, max_length=20)
    capacity: int = Field(default=2, ge=1, le=10)


class RiderLocationUpdate(BaseModel):
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)


class RiderResponse(BaseModel):
    id: int
    name: str
    phone: str
    latitude: float | None
    longitude: float | None
    is_available: bool
    is_online: bool
    capacity: int

    class Config:
        from_attributes = True