from fastapi import (
    APIRouter, Depends, Path, Header, Query
)

from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.auth import require_roles
from app.models.user import User, UserRole

from app.schemas.order import (
    CheckoutRequest,
    OrderResponse
)
from app.schemas.order import (
    OrderPageResponse,
    OrderTrackingResponse,
    OrderStatusUpdateRequest,
    CancelOrderRequest
)

from app.services import order_service

router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)

customer_only = require_roles(UserRole.CUSTOMER)
admin_only = require_roles(UserRole.ADMIN)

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
    "/admin/all/{order_id}",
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

@router.get(
    "",
    response_model=OrderPageResponse
)
def get_my_orders(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return order_service.get_order_history(
        db,
        current_user.id,
        limit,
        offset
    )

@router.get(
    "/admin/all",
    response_model=OrderPageResponse
)
def get_all_orders(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only)
):

    return order_service.get_order_history(
        db,
        user_id=None,
        limit=limit,
        offset=offset
    )

@router.get(
    "/{order_id}/tracking",
    response_model=OrderTrackingResponse
)
def track_order(
    order_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return order_service.get_order_tracking(
        db,
        current_user.id,
        order_id
    )

@router.patch(
    "/{order_id}/cancel",
    response_model=OrderResponse
)
def cancel_order(
    request: CancelOrderRequest,
    order_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return order_service.cancel_order(
        db,
        current_user.id,
        order_id,
        request.reason
    )

@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse
)
def update_order_status(
    request: OrderStatusUpdateRequest,
    order_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_only)
):

    return order_service.update_order_status(
        db,
        order_id,
        request.status,
        current_user.id,
        request.remarks
    )