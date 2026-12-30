from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.core.exceptions import ConflictException
from app.services.inventory_service import change_stock

@pytest.mark.parametrize(
    "initial,change,expected",
    [
        (50, 20, 70),
        (50, -10, 40),
        (10, -10, 0),
        (0, 5, 5)
    ]
)
def test_stock_change(initial, change, expected):

    db = Mock()

    product = SimpleNamespace(
        id=1,
        stock_quantity=initial
    )

    transaction = change_stock(
        db=db,
        product=product,
        quantity_change=change,
        transaction_type=(
            "STOCK_IN" if change > 0 else "STOCK_OUT"
        ),
        performed_by=1
    )

    assert product.stock_quantity == expected

    assert transaction.previous_stock == initial

    assert transaction.current_stock == expected

    db.add.assert_called_once_with(transaction)

    db.commit.assert_not_called()

def test_insufficient_stock():

    db = Mock()

    product = SimpleNamespace(
        id=1,
        stock_quantity=5
    )

    with pytest.raises(ConflictException):

        change_stock(
            db=db,
            product=product,
            quantity_change=-10,
            transaction_type="STOCK_OUT",
            performed_by=1
        )

    assert product.stock_quantity == 5

    db.add.assert_not_called()