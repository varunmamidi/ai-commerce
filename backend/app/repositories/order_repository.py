from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.order import Order, OrderItem
from app.models.payment import Payment
from app.models.product import Product
from app.models.category import Category

from sqlalchemy import func
from app.models.order import OrderStatusHistory

def find_by_request(
    db: Session,
    user_id: int,
    idempotency_key: str
):

    statement = select(Order).where(
        Order.user_id == user_id,
        Order.idempotency_key == idempotency_key
    )

    return db.scalar(statement)

def find_by_id(db: Session, order_id: int):

    return db.get(Order, order_id)

def lock_products(
    db: Session,
    product_ids: list[int]
):

    statement = (
        select(Product)
        .where(Product.id.in_(product_ids))
        .order_by(Product.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    products = db.scalars(statement).all()

    return {
        product.id: product
        for product in products
    }

def lock_categories(
    db: Session,
    category_ids: list[int]
):

    statement = (
        select(Category)
        .where(Category.id.in_(category_ids))
        .order_by(Category.id)
        .with_for_update(read=True)
        .execution_options(populate_existing=True)
    )

    categories = db.scalars(statement).all()

    return {
        category.id: category
        for category in categories
    }

def save_order(db: Session, order: Order):

    db.add(order)

    db.flush()

    return order

def save_order_item(db: Session, item: OrderItem):

    db.add(item)

def save_payment(db: Session, payment: Payment):

    db.add(payment)

def find_order_items(db: Session, order_id: int):

    statement = (
        select(OrderItem)
        .where(OrderItem.order_id == order_id)
        .order_by(OrderItem.id)
    )

    return list(db.scalars(statement).all())

def find_payment(db: Session, order_id: int):

    statement = select(Payment).where(
        Payment.order_id == order_id
    )

    return db.scalar(statement)


def find_orders(
    db: Session,
    user_id: int | None = None,
    limit: int = 10,
    offset: int = 0
):

    statement = select(Order)

    if user_id is not None:

        statement = statement.where(
            Order.user_id == user_id
        )

    count_statement = select(
        func.count()
    ).select_from(statement.subquery())

    total = db.scalar(count_statement) or 0

    statement = (
        statement
        .order_by(
            Order.created_at.desc(),
            Order.id.desc()
        )
        .limit(limit)
        .offset(offset)
    )

    orders = list(db.scalars(statement).all())

    return orders, total

def lock_order(db: Session, order_id: int):

    statement = (
        select(Order)
        .where(Order.id == order_id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )

    return db.scalar(statement)

def save_status_history(
    db: Session,
    order_id: int,
    status: str,
    changed_by: int,
    remarks: str | None = None
):

    history = OrderStatusHistory(
        order_id=order_id,
        status=status,
        changed_by=changed_by,
        remarks=remarks
    )

    db.add(history)

    return history

def find_status_history(
    db: Session,
    order_id: int
):

    statement = (
        select(OrderStatusHistory)
        .where(
            OrderStatusHistory.order_id == order_id
        )
        .order_by(
            OrderStatusHistory.created_at,
            OrderStatusHistory.id
        )
    )

    return list(db.scalars(statement).all())