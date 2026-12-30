from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.review import Review
from app.models.user import User
from app.models.order import Order, OrderItem, OrderStatus

def has_verified_purchase(
    db: Session,
    user_id: int,
    product_id: int
):

    statement = (
        select(OrderItem.id)
        .join(
            Order,
            OrderItem.order_id == Order.id
        )
        .where(
            Order.user_id == user_id,
            OrderItem.product_id == product_id,
            Order.status == OrderStatus.DELIVERED.value
        )
    )

    return bool(
        db.scalar(select(statement.exists()))
    )

def find_by_id(db: Session, review_id: int):

    return db.get(Review, review_id)

def find_by_user_and_product(
    db: Session,
    user_id: int,
    product_id: int
):

    statement = select(Review).where(
        Review.user_id == user_id,
        Review.product_id == product_id
    )

    return db.scalar(statement)

def save_review(db: Session, review: Review):

    db.add(review)

    return review

def delete_review(db: Session, review: Review):

    db.delete(review)

def find_product_reviews(
    db: Session,
    product_id: int,
    limit: int,
    offset: int
):

    statement = (
        select(Review, User.name)
        .join(User, Review.user_id == User.id)
        .where(Review.product_id == product_id)
        .order_by(
            Review.created_at.desc(),
            Review.id.desc()
        )
        .limit(limit)
        .offset(offset)
    )

    count_statement = select(
        func.count(Review.id)
    ).where(
        Review.product_id == product_id
    )

    total = db.scalar(count_statement) or 0

    return db.execute(statement).all(), total

def get_rating_distribution(
    db: Session,
    product_id: int
):

    statement = (
        select(
            Review.rating,
            func.count(Review.id)
        )
        .where(Review.product_id == product_id)
        .group_by(Review.rating)
    )

    return db.execute(statement).all()