from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.exceptions import (
    ConflictException,
    NotFoundException
)

from app.models.inventory import InventoryTransaction
from app.models.product import Product
from app.models.user import User, UserRole

from app.schemas.inventory import StockAdjustmentRequest
from app.repositories import inventory_repository

def validate_product_access(
    product: Product,
    current_user: User
):

    if product is None:

        raise NotFoundException("Product not found")

    if current_user.role == UserRole.ADMIN:

        return

    if (
        current_user.role != UserRole.SELLER
        or product.seller_id != current_user.id
    ):

        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

def change_stock(
    db: Session,
    product: Product,
    quantity_change: int,
    transaction_type: str,
    performed_by: int,
    remarks: str | None = None,
    order_id: int | None = None
):

    previous_stock = product.stock_quantity

    current_stock = previous_stock + quantity_change

    if current_stock < 0:

        raise ConflictException(
            "Insufficient inventory"
        )

    if quantity_change == 0:

        raise ConflictException(
            "Stock change cannot be zero"
        )

    product.stock_quantity = current_stock

    transaction = InventoryTransaction(
        product_id=product.id,
        transaction_type=transaction_type,
        quantity_change=quantity_change,
        previous_stock=previous_stock,
        current_stock=current_stock,
        performed_by=performed_by,
        order_id=order_id,
        remarks=remarks
    )

    inventory_repository.save_transaction(
        db, transaction
    )

    return transaction

def adjust_stock(
    db: Session,
    request: StockAdjustmentRequest,
    current_user: User
):

    try:

        product = inventory_repository.lock_product(
            db, request.product_id
        )

        validate_product_access(
            product, current_user
        )

        quantity_change = request.quantity

        if request.transaction_type == "STOCK_OUT":

            quantity_change = -request.quantity

        transaction = change_stock(
            db=db,
            product=product,
            quantity_change=quantity_change,
            transaction_type=request.transaction_type,
            performed_by=current_user.id,
            remarks=request.remarks
        )

        db.commit()
        db.refresh(transaction)

        return transaction

    except Exception:

        db.rollback()
        raise

def get_inventory_history(
    db: Session,
    product_id: int,
    current_user: User,
    limit: int,
    offset: int
):

    product = db.get(Product, product_id)

    validate_product_access(
        product, current_user
    )

    return inventory_repository.find_history(
        db, product_id, limit, offset
    )

def get_low_stock_products(
    db: Session,
    current_user: User,
    threshold: int
):

    seller_id = None

    if current_user.role == UserRole.SELLER:

        seller_id = current_user.id

    return inventory_repository.find_low_stock(
        db, threshold, seller_id
    )