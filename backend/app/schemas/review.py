from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

class ReviewRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    rating: int = Field(ge=1, le=5)

    title: str = Field(
        min_length=3,
        max_length=200
    )

    comment: str = Field(
        min_length=5,
        max_length=2000
    )

class CreateReviewRequest(ReviewRequest):

    product_id: int = Field(gt=0)

class ReviewResponse(BaseModel):

    id: int
    product_id: int
    customer_name: str
    rating: int
    title: str
    comment: str
    verified_purchase: bool
    created_at: datetime
    updated_at: datetime

class ReviewPageResponse(BaseModel):

    items: list[ReviewResponse]
    total: int
    limit: int
    offset: int
    has_more: bool

class RatingSummaryResponse(BaseModel):

    product_id: int
    average_rating: float | None
    total_reviews: int
    rating_distribution: dict[int, int]