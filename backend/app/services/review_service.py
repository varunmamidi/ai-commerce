from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import (
    ConflictException,
    NotFoundException
)

from app.models.review import Review
from app.models.user import User

from app.schemas.review import (
    CreateReviewRequest,
    ReviewRequest
)

from app.repositories import review_repository
from app.services import product_service

def build_review_response(
    review: Review,
    customer_name: str
):

    return {
        "id": review.id,
        "product_id": review.product_id,
        "customer_name": customer_name,
        "rating": review.rating,
        "title": review.title,
        "comment": review.comment,
        "verified_purchase": True,
        "created_at": review.created_at,
        "updated_at": review.updated_at
    }

def create_review(
    db: Session,
    request: CreateReviewRequest,
    current_user: User
):

    product_service.get_product_by_id(
        db, request.product_id
    )

    verified = review_repository.has_verified_purchase(
        db,
        current_user.id,
        request.product_id
    )

    if not verified:

        raise HTTPException(
            status_code=403,
            detail="Only verified purchases can be reviewed"
        )

    existing = review_repository.find_by_user_and_product(
        db,
        current_user.id,
        request.product_id
    )

    if existing:

        raise ConflictException(
            "You have already reviewed this product"
        )

    review = Review(
        user_id=current_user.id,
        product_id=request.product_id,
        rating=request.rating,
        title=request.title,
        comment=request.comment
    )

    try:

        review_repository.save_review(db, review)

        db.commit()
        db.refresh(review)

        return build_review_response(
            review, current_user.name
        )

    except IntegrityError as exc:

        db.rollback()

        raise ConflictException(
            "Review already exists or violates a constraint"
        ) from exc

def get_owned_review(
    db: Session,
    review_id: int,
    user_id: int
):

    review = review_repository.find_by_id(
        db, review_id
    )

    if review is None or review.user_id != user_id:

        raise NotFoundException("Review not found")

    return review

def update_review(
    db: Session,
    review_id: int,
    request: ReviewRequest,
    current_user: User
):

    review = get_owned_review(
        db, review_id, current_user.id
    )

    review.rating = request.rating
    review.title = request.title
    review.comment = request.comment

    db.commit()
    db.refresh(review)

    return build_review_response(
        review, current_user.name
    )

def delete_review(
    db: Session,
    review_id: int,
    current_user: User
):

    review = get_owned_review(
        db, review_id, current_user.id
    )

    review_repository.delete_review(db, review)

    db.commit()

def get_product_reviews(
    db: Session,
    product_id: int,
    limit: int,
    offset: int
):

    product_service.get_product_by_id(
        db, product_id
    )

    rows, total = review_repository.find_product_reviews(
        db, product_id, limit, offset
    )

    items = [
        build_review_response(review, customer_name)
        for review, customer_name in rows
    ]

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": offset + len(items) < total
    }

def calculate_rating_summary(rows):

    distribution = {
        rating: 0 for rating in range(1, 6)
    }

    for rating, count in rows:

        distribution[rating] = count

    total_reviews = sum(distribution.values())

    weighted_total = sum(
        rating * count
        for rating, count in distribution.items()
    )

    average_rating = (
        round(weighted_total / total_reviews, 2)
        if total_reviews > 0
        else None
    )

    return {
        "average_rating": average_rating,
        "total_reviews": total_reviews,
        "rating_distribution": distribution
    }

def get_rating_summary(
    db: Session,
    product_id: int
):

    product_service.get_product_by_id(
        db, product_id
    )

    rows = review_repository.get_rating_distribution(
        db, product_id
    )

    return {
        "product_id": product_id,
        **calculate_rating_summary(rows)
    }