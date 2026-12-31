import json
import time

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.database import get_db, SessionLocal
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.order import Order
from app.models.rider import Rider


router = APIRouter(
    prefix="/api/orders",
    tags=["Live Tracking"]
)


@router.get("/{order_id}/track")
def track_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if current_user.role == "customer":
        if order.customer_id != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You can only track your own orders"
            )

    elif current_user.role == "rider":
        rider = db.query(Rider).filter(
            Rider.user_id == current_user.id
        ).first()

        if not rider or order.rider_id != rider.id:
            raise HTTPException(
                status_code=403,
                detail="You can only track your assigned orders"
            )

    elif current_user.role not in ["restaurant", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to track this order"
        )

    def event_stream():
        tracking_db = SessionLocal()
        last_update = None

        try:
            while True:
                current_order = tracking_db.query(Order).filter(
                    Order.id == order_id
                ).first()

                if not current_order:
                    break

                rider_location = None

                if current_order.rider_id:
                    rider_location = tracking_db.query(Rider).filter(
                        Rider.id == current_order.rider_id
                    ).first()

                update = {
                    "order_id": current_order.id,
                    "status": current_order.status,
                    "rider": None
                }

                if rider_location:
                    update["rider"] = {
                        "latitude": rider_location.latitude,
                        "longitude": rider_location.longitude
                    }

                update_json = json.dumps(update)

                if update_json != last_update:
                    yield f"event: order_update\ndata: {update_json}\n\n"
                    last_update = update_json

                if current_order.status in ["delivered", "cancelled"]:
                    break

                time.sleep(2)

        finally:
            tracking_db.close()

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive"
        }
    )