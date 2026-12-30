from fastapi import (
    APIRouter, Depends, Path, Header
)

from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.auth import require_roles
from app.models.user import User, UserRole

from app.schemas.order import (
    CheckoutRequest,
    OrderResponse
)

from app.services import order_service

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)

customer_only = require_roles(UserRole.CUSTOMER)

@router.post(
    "",
    response_model=OrderResponse,
    status_code=201
)
def place_order(
    request: CheckoutRequest,

    idempotency_key: str = Header(
        alias="Idempotency-Key",
        min_length=1,
        max_length=100
    ),

    db: Session = Depends(get_db),

    current_user: User = Depends(customer_only)
):

    return order_service.place_order(
        db,
        current_user.id,
        request,
        idempotency_key
    )

@router.get(
    "/{order_id}",
    response_model=OrderResponse
)
def get_order(
    order_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return order_service.get_order(
        db,
        current_user.id,
        order_id
    )