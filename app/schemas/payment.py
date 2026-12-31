from pydantic import BaseModel, Field


class PaymentWebhook(BaseModel):
    event_id: str = Field(..., min_length=1, max_length=150)
    order_id: int = Field(..., gt=0)
    payment_reference: str = Field(..., min_length=1, max_length=150)
    amount: float = Field(..., gt=0)
    status: str