from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.order import OrderCreate, OrderResponse
from app.schemas.order_status import (
    OrderStatusUpdate,
    OrderHistoryResponse
)
from app.services.order_service import (
    create_order,
    get_order,
    update_order_status,
    get_order_history
)
from app.auth.dependencies import get_current_user
from app.models.user import User


router = APIRouter(
    prefix="/api/orders",
    tags=["Orders"]
)


@router.post("/", response_model=OrderResponse)
def create_new_order(
    order_data: OrderCreate,
    idempotency_key: str = Header(..., alias="Idempotency-Key"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role != "customer":
        raise HTTPException(
            status_code=403,
            detail="Only customers can create orders"
        )

    if not idempotency_key.strip():
        raise HTTPException(
            status_code=400,
            detail="Idempotency-Key cannot be empty"
        )

    return create_order(
        db=db,
        customer_id=current_user.id,
        order_data=order_data,
        idempotency_key=idempotency_key
    )


@router.get("/{order_id}", response_model=OrderResponse)
def read_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_order(db, order_id)


@router.post("/{order_id}/status", response_model=OrderResponse)
def change_order_status(
    order_id: int,
    status_data: OrderStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_order_status(
        db=db,
        order_id=order_id,
        new_status=status_data.status,
        current_user=current_user
    )


@router.get(
    "/{order_id}/history",
    response_model=list[OrderHistoryResponse]
)
def read_order_history(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_order_history(
        db=db,
        order_id=order_id,
        current_user=current_user
    )