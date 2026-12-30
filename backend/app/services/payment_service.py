from decimal import Decimal
from uuid import uuid4

from app.models.payment import (
    Payment,
    PaymentMethod,
    PaymentStatus
)

def process_payment(
    order_id: int,
    amount: Decimal,
    payment_method: PaymentMethod
) -> Payment:

    status = PaymentStatus.SUCCESS

    if payment_method == PaymentMethod.COD:

        status = PaymentStatus.PENDING

    return Payment(
        order_id=order_id,
        transaction_id=f"MOCK-{uuid4().hex}",
        amount=amount,
        payment_method=payment_method.value,
        status=status.value
    )