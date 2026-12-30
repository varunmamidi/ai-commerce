from fastapi import (
    APIRouter, Depends, Path, Query, Response
)

from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.auth import require_roles
from app.models.user import User, UserRole

from app.schemas.review import (
    CreateReviewRequest,
    ReviewRequest,
    ReviewResponse,
    ReviewPageResponse,
    RatingSummaryResponse
)

from app.services import review_service

router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)

customer_only = require_roles(UserRole.CUSTOMER)

@router.post(
    "",
    response_model=ReviewResponse,
    status_code=201
)
def create_review(
    request: CreateReviewRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return review_service.create_review(
        db, request, current_user
    )

@router.put(
    "/{review_id}",
    response_model=ReviewResponse
)
def update_review(
    request: ReviewRequest,
    review_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    return review_service.update_review(
        db, review_id, request, current_user
    )

@router.delete(
    "/{review_id}",
    status_code=204
)
def delete_review(
    review_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(customer_only)
):

    review_service.delete_review(
        db, review_id, current_user
    )

    return Response(status_code=204)

@router.get(
    "/product/{product_id}",
    response_model=ReviewPageResponse
)
def get_product_reviews(
    product_id: int = Path(gt=0),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):

    return review_service.get_product_reviews(
        db, product_id, limit, offset
    )

@router.get(
    "/product/{product_id}/summary",
    response_model=RatingSummaryResponse
)
def get_rating_summary(
    product_id: int = Path(gt=0),
    db: Session = Depends(get_db)
):

    return review_service.get_rating_summary(
        db, product_id
    )