import os
import hmac
import hashlib

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.payment import Payment
from app.schemas.payment import PaymentWebhook


WEBHOOK_SECRET = os.getenv(
    "PAYMENT_WEBHOOK_SECRET",
    "whsec_aiopen_r2_test"
)


def verify_webhook_signature(
    payload: bytes,
    signature: str
) -> bool:
    expected_signature = hmac.new(
        WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()

    return hmac.compare_digest(
        expected_signature,
        signature
    )


def process_payment_webhook(
    db: Session,
    payment_data: PaymentWebhook
):
    existing_event = db.query(Payment).filter(
        Payment.webhook_event_id == payment_data.event_id
    ).first()

    if existing_event:
        return existing_event

    payment = Payment(
        order_id=payment_data.order_id,
        payment_reference=payment_data.payment_reference,
        amount=payment_data.amount,
        status=payment_data.status,
        webhook_event_id=payment_data.event_id
    )

    db.add(payment)
    db.commit()
    db.refresh(payment)

    return payment