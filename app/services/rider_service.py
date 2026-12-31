
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.rider import Rider
from app.models.rider_location import RiderLocation
from app.models.user import User

from app.schemas.rider import (
    RiderCreate,
    RiderLocationUpdate
)


def create_rider(
    db: Session,
    rider_data: RiderCreate,
    user_id: int
):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user or user.role != "rider":
        raise HTTPException(
            status_code=403,
            detail="Valid rider account required"
        )

    existing_rider = db.query(Rider).filter(
        Rider.phone == rider_data.phone
    ).first()

    if existing_rider:
        raise HTTPException(
            status_code=400,
            detail="Rider with this phone number already exists"
        )

    existing_profile = db.query(Rider).filter(
        Rider.user_id == user_id
    ).first()

    if existing_profile:
        raise HTTPException(
            status_code=400,
            detail="Rider profile already exists"
        )

    rider = Rider(
        user_id=user_id,
        name=rider_data.name,
        phone=rider_data.phone,
        capacity=rider_data.capacity,
        is_online=False,
        is_available=True
    )

    db.add(rider)
    db.commit()
    db.refresh(rider)

    return rider


def update_rider_location(
    db: Session,
    rider_id: int,
    location_data: RiderLocationUpdate
):
    rider = db.query(Rider).filter(
        Rider.id == rider_id
    ).first()

    if not rider:
        raise HTTPException(
            status_code=404,
            detail="Rider not found"
        )

    rider.latitude = location_data.latitude
    rider.longitude = location_data.longitude
    rider.is_online = True

    location = RiderLocation(
        rider_id=rider_id,
        latitude=location_data.latitude,
        longitude=location_data.longitude
    )

    db.add(location)
    db.commit()
    db.refresh(rider)

    return rider
