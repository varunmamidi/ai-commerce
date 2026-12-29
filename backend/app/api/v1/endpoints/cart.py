from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.auth import require_roles
from app.models.user import User, UserRole

from app.schemas.cart import (
    AddCartItemRequest,
    UpdateCartItemRequest,
    CartResponse
)

from app.services import cart_service

router = APIRouter(
    prefix="/cart",
    tags=["Cart"]
)

customer_only = require_roles(UserRole.CUSTOMER)

@router.get("", response_model=CartResponse)
def get_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return cart_service.get_cart(
        db, current_user.id
    )

@router.post("/items", response_model=CartResponse)
def add_item(
    request: AddCartItemRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return cart_service.add_item(
        db,
        current_user.id,
        request.product_id,
        request.quantity
    )

@router.patch(
    "/items/{product_id}",
    response_model=CartResponse
)
def update_item(
    request: UpdateCartItemRequest,
    product_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return cart_service.update_item(
        db,
        current_user.id,
        product_id,
        request.quantity
    )

@router.delete(
    "/items/{product_id}",
    response_model=CartResponse
)
def remove_item(
    product_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return cart_service.remove_item(
        db,
        current_user.id,
        product_id
    )

@router.delete("", response_model=CartResponse)
def clear_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return cart_service.clear_cart(
        db, current_user.id
    )