from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.inventory import InventoryTransaction
from app.models.product import Product

def lock_product(db: Session, product_id: int):

    statement = (
        select(Product)
        .where(Product.id == product_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.scalar(statement)

def save_transaction(
    db: Session,
    transaction: InventoryTransaction
):

    db.add(transaction)

    return transaction

def find_history(
    db: Session,
    product_id: int,
    limit: int,
    offset: int
):

    statement = (
        select(InventoryTransaction)
        .where(
            InventoryTransaction.product_id == product_id
        )
        .order_by(InventoryTransaction.id.desc())
        .limit(limit)
        .offset(offset)
    )

    return list(db.scalars(statement).all())

def find_low_stock(
    db: Session,
    threshold: int,
    seller_id: int | None = None
):

    statement = select(Product).where(
        Product.stock_quantity <= threshold,
        Product.is_active.is_(True)
    )

    if seller_id is not None:

        statement = statement.where(
            Product.seller_id == seller_id
        )

    statement = statement.order_by(
        Product.stock_quantity,
        Product.id
    )

    return list(db.scalars(statement).all())