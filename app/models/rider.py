
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Float,
    DateTime,
    ForeignKey
)
from sqlalchemy.sql import func

from app.database import Base


class Rider(Base):
    __tablename__ = "riders"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=True
    )

    name = Column(String(100), nullable=False)
    phone = Column(String(20), unique=True, nullable=False)

    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    is_available = Column(Boolean, default=True)
    is_online = Column(Boolean, default=False)
    capacity = Column(Integer, default=2)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
