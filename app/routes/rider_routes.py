
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.rider import (
    RiderCreate,
    RiderLocationUpdate,
    RiderResponse
)
from app.services.rider_service import (
    create_rider,
    update_rider_location
)
from app.services.dispatch_service import (
    get_rider_offers,
    accept_rider_offer
)
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.rider import Rider

router = APIRouter(
    prefix="/api/riders",
    tags=["Riders"]
)


def get_owned_rider(db: Session, current_user: User):
    if current_user.role != "rider":
        raise HTTPException(
            status_code=403,
            detail="Only riders can access this resource"
        )

    rider = db.query(Rider).filter(
        Rider.user_id == current_user.id
    ).first()

    if not rider:
        raise HTTPException(
            status_code=404,
            detail="Rider profile not found"
        )

    return rider


@router.post("/", response_model=RiderResponse)
def register_rider(
    rider_data: RiderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return create_rider(
        db=db,
        rider_data=rider_data,
        user_id=current_user.id
    )


@router.post("/{rider_id}/location", response_model=RiderResponse)
def update_location(
    rider_id: int,
    location_data: RiderLocationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rider = get_owned_rider(db, current_user)

    if rider.id != rider_id:
        raise HTTPException(
            status_code=403,
            detail="You can only update your own location"
        )

    return update_rider_location(
        db=db,
        rider_id=rider.id,
        location_data=location_data
    )


@router.get("/{rider_id}/offers")
def read_rider_offers(
    rider_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rider = get_owned_rider(db, current_user)

    if rider.id != rider_id:
        raise HTTPException(
            status_code=403,
            detail="You can only view your own offers"
        )

    offers = get_rider_offers(db, rider.id)

    return [
        {
            "id": offer.id,
            "order_id": offer.order_id,
            "rider_id": offer.rider_id,
            "status": offer.status,
            "expires_at": offer.expires_at
        }
        for offer in offers
    ]


@router.post("/{rider_id}/offers/{offer_id}/accept")
def accept_offer(
    rider_id: int,
    offer_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rider = get_owned_rider(db, current_user)

    if rider.id != rider_id:
        raise HTTPException(
            status_code=403,
            detail="You can only accept your own offers"
        )

    return accept_rider_offer(
        db=db,
        rider_id=rider.id,
        offer_id=offer_id
    )
