from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.auth import require_roles
from app.models.user import User, UserRole

from app.schemas.inventory import (
    StockAdjustmentRequest,
    InventoryTransactionResponse,
    LowStockResponse
)

from app.services import inventory_service

router = APIRouter(
    prefix="/inventory",
    tags=["Inventory"]
)

staff_only = require_roles(
    UserRole.ADMIN,
    UserRole.SELLER
)

@router.post(
    "/adjust",
    response_model=InventoryTransactionResponse
)
def adjust_stock(
    request: StockAdjustmentRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(staff_only)
):

    return inventory_service.adjust_stock(
        db, request, current_user
    )

@router.get(
    "/low-stock",
    response_model=list[LowStockResponse]
)
def get_low_stock(
    threshold: int = Query(default=5, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(staff_only)
):

    return inventory_service.get_low_stock_products(
        db, current_user, threshold
    )

@router.get(
    "/{product_id}/history",
    response_model=list[InventoryTransactionResponse]
)
def get_inventory_history(
    product_id: int = Path(gt=0),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(staff_only)
):

    return inventory_service.get_inventory_history(
        db,
        product_id,
        current_user,
        limit,
        offset
    )