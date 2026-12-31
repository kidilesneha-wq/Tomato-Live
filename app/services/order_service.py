
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.order import Order
from app.models.order_history import OrderHistory
from app.schemas.order import OrderCreate
from app.services.dispatch_service import create_rider_offer


VALID_TRANSITIONS = {
    "assigned": ["picked_up"],
    "confirmed": ["preparing", "cancelled"],
    "preparing": ["ready"],
    "ready": ["picked_up"],
    "picked_up": ["delivered"],
    "delivered": [],
    "cancelled": []
}

ROLE_TRANSITIONS = {
    "customer": ["cancelled"],
    "restaurant": ["confirmed", "preparing", "ready"],
    "rider": ["picked_up", "delivered"]
}


def create_order(
    db: Session,
    customer_id: int,
    order_data: OrderCreate,
    idempotency_key: str
):
    existing_order = db.query(Order).filter(
        Order.idempotency_key == idempotency_key
    ).first()

    if existing_order:
        return existing_order

    new_order = Order(
        customer_id=customer_id,
        restaurant_id=order_data.restaurant_id,
        delivery_address=order_data.delivery_address,
        delivery_latitude=order_data.delivery_latitude,
        delivery_longitude=order_data.delivery_longitude,
        total_amount=order_data.total_amount,
        idempotency_key=idempotency_key,
        status="pending"
    )

    try:
        db.add(new_order)
        db.commit()
        db.refresh(new_order)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create order"
        )

    try:
        create_rider_offer(
            db=db,
            order_id=new_order.id,
            restaurant_id=new_order.restaurant_id
        )
    except HTTPException as error:
        if error.status_code != 404:
            raise

    return new_order


def get_order(db: Session, order_id: int):
    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


def update_order_status(
    db: Session,
    order_id: int,
    new_status: str,
    current_user
):
    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    old_status = order.status
    role = current_user.role

    if new_status not in VALID_TRANSITIONS:
        raise HTTPException(
            status_code=400,
            detail="Invalid order status"
        )

    if new_status not in VALID_TRANSITIONS[old_status]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot change order from {old_status} to {new_status}"
        )

    if role == "admin":
        pass
    elif new_status not in ROLE_TRANSITIONS.get(role, []):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to perform this status update"
        )

    if role == "customer" and order.customer_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only cancel your own orders"
        )

    if role == "rider":
        from app.models.rider import Rider

        rider = db.query(Rider).filter(
            Rider.user_id == current_user.id
        ).first()

        if not rider or order.rider_id != rider.id:
            raise HTTPException(
                status_code=403,
                detail="Only the assigned rider can update this order"
            )

    try:
        history = OrderHistory(
            order_id=order.id,
            old_status=old_status,
            new_status=new_status,
            changed_by=current_user.id
        )

        order.status = new_status

        db.add(history)
        db.commit()
        db.refresh(order)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update order status"
        )

    return order
def get_order_history(db: Session, order_id: int, current_user):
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
                detail="You can only view your own order history"
            )

    elif current_user.role == "rider":
        from app.models.rider import Rider

        rider = db.query(Rider).filter(
            Rider.user_id == current_user.id
        ).first()

        if not rider or order.rider_id != rider.id:
            raise HTTPException(
                status_code=403,
                detail="You can only view your assigned order history"
            )

    elif current_user.role not in ["restaurant", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to view this history"
        )

    return db.query(OrderHistory).filter(
        OrderHistory.order_id == order_id
    ).order_by(OrderHistory.created_at.asc()).all()