from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database import Base


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    payment_reference = Column(String(150), unique=True, nullable=False)
    amount = Column(Float, nullable=False)
    status = Column(String(30), default="pending", nullable=False)
    webhook_event_id = Column(String(150), unique=True, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())