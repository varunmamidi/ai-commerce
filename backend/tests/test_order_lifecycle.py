import pytest

from app.core.exceptions import ConflictException
from app.services.order_service import (
    validate_status_transition
)

@pytest.mark.parametrize(
    "current_status,new_status",
    [
        ("CONFIRMED", "PROCESSING"),
        ("CONFIRMED", "CANCELLED"),
        ("PROCESSING", "SHIPPED"),
        ("PROCESSING", "CANCELLED"),
        ("SHIPPED", "DELIVERED")
    ]
)
def test_valid_transition(
    current_status,
    new_status
):

    validate_status_transition(
        current_status,
        new_status
    )

@pytest.mark.parametrize(
    "current_status,new_status",
    [
        ("CONFIRMED", "DELIVERED"),
        ("SHIPPED", "CANCELLED"),
        ("DELIVERED", "PROCESSING"),
        ("CANCELLED", "SHIPPED")
    ]
)
def test_invalid_transition(
    current_status,
    new_status
):

    with pytest.raises(ConflictException):

        validate_status_transition(
            current_status,
            new_status
        )