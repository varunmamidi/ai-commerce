import pytest

from pydantic import ValidationError

from app.schemas.review import ReviewRequest
from app.services.review_service import (
    calculate_rating_summary
)

def test_average_rating():

    rows = [
        (5, 6),
        (4, 3),
        (2, 1)
    ]

    result = calculate_rating_summary(rows)

    assert result["average_rating"] == 4.4

    assert result["total_reviews"] == 10

    assert result["rating_distribution"][5] == 6

def test_no_reviews():

    result = calculate_rating_summary([])

    assert result["average_rating"] is None

    assert result["total_reviews"] == 0

@pytest.mark.parametrize("rating", [-1, 0, 6, 10])
def test_invalid_rating(rating):

    with pytest.raises(ValidationError):

        ReviewRequest(
            rating=rating,
            title="Sample review",
            comment="Sample product review comment"
        )