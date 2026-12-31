
from datetime import datetime, timedelta, timezone
from math import radians, sin, cos, sqrt, atan2

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.rider import Rider
from app.models.rider_offer import RiderOffer
from app.models.restaurant import Restaurant
from app.models.order import Order


def calculate_distance(lat1, lon1, lat2, lon2):
    earth_radius = 6371

    lat1 = radians(float(lat1))
    lon1 = radians(float(lon1))
    lat2 = radians(float(lat2))
    lon2 = radians(float(lon2))

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return earth_radius * c


def find_nearest_rider(db: Session, latitude: float, longitude: float):
    riders = db.query(Rider).filter(
        Rider.is_online.is_(True),
        Rider.is_available.is_(True),
        Rider.latitude.isnot(None),
        Rider.longitude.isnot(None)
    ).all()

    if not riders:
        raise HTTPException(
            status_code=404,
            detail="No available riders found"
        )

    return min(
        riders,
        key=lambda rider: calculate_distance(
            latitude,
            longitude,
            rider.latitude,
            rider.longitude
        )
    )


def create_rider_offer(
    db: Session,
    order_id: int,
    restaurant_id: int
):
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id,
        Restaurant.is_active.is_(True)
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Active restaurant not found"
        )

    existing_offer = db.query(RiderOffer).filter(
        RiderOffer.order_id == order_id,
        RiderOffer.status == "pending"
    ).first()

    if existing_offer:
        raise HTTPException(
            status_code=400,
            detail="Order already has a pending rider offer"
        )

    rider = find_nearest_rider(
        db,
        float(restaurant.latitude),
        float(restaurant.longitude)
    )

    offer = RiderOffer(
        order_id=order_id,
        rider_id=rider.id,
        status="pending",
       expires_at=datetime.now(timezone.utc) + timedelta(minutes=5)
    )

    db.add(offer)
    db.commit()
    db.refresh(offer)

    return {
        "message": "Rider offer created successfully",
        "order_id": order_id,
        "restaurant_id": restaurant.id,
        "rider_id": rider.id,
        "offer_id": offer.id,
        "expires_at": offer.expires_at
    }


def get_rider_offers(db: Session, rider_id: int):
    return db.query(RiderOffer).filter(
        RiderOffer.rider_id == rider_id,
        RiderOffer.status == "pending",
        RiderOffer.expires_at > datetime.now(timezone.utc)
    ).all()


def accept_rider_offer(
    db: Session,
    rider_id: int,
    offer_id: int
):
    offer = db.query(RiderOffer).filter(
        RiderOffer.id == offer_id,
        RiderOffer.rider_id == rider_id
    ).with_for_update().first()

    if not offer:
        raise HTTPException(
            status_code=404,
            detail="Rider offer not found"
        )

    if offer.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Offer is no longer pending"
        )

    now = datetime.now(timezone.utc)

    expires_at = offer.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= now:
        offer.status = "expired"
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="Offer has expired"
        )

    rider = db.query(Rider).filter(
        Rider.id == rider_id
    ).first()

    if not rider or not rider.is_online or not rider.is_available:
        raise HTTPException(
            status_code=400,
            detail="Rider is not available"
        )

    order = db.query(Order).filter(
        Order.id == offer.order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.rider_id is not None:
        raise HTTPException(
            status_code=400,
            detail="Order is already assigned"
        )

    offer.status = "accepted"
    offer.accepted_at = now

    order.rider_id = rider.id
    order.status = "assigned"

    rider.is_available = False

    try:
        db.commit()
        db.refresh(offer)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to accept rider offer"
        )

    return {
        "message": "Rider offer accepted successfully",
        "offer_id": offer.id,
        "order_id": order.id,
        "rider_id": rider.id,
        "order_status": order.status
    }
