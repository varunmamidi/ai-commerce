from decimal import Decimal

from fastapi.testclient import TestClient

from app.main import app
from app.models.payment import PaymentMethod
from app.services.payment_service import process_payment

client = TestClient(app)

def test_mock_upi_payment():

    payment = process_payment(
        order_id=1,
        amount=Decimal("1000.00"),
        payment_method=PaymentMethod.UPI
    )

    assert payment.status == "SUCCESS"

    assert payment.amount == Decimal("1000.00")

    assert payment.transaction_id.startswith("MOCK-")

def test_cash_on_delivery():

    payment = process_payment(
        order_id=1,
        amount=Decimal("1000.00"),
        payment_method=PaymentMethod.COD
    )

    assert payment.status == "PENDING"

def test_checkout_without_authentication():

    response = client.post(
        "/api/v1/orders",
        headers={
            "Idempotency-Key": "test-checkout"
        },
        json={
            "shipping_address": "Demo address Hyderabad",
            "payment_method": "UPI",
            "expected_total": "1000.00"
        }
    )

    assert response.status_code == 401

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.core.exceptions import AppException
from app.schemas.order import CheckoutRequest
from app.services import order_service

def test_payment_failure_rolls_back(monkeypatch):

    db = Mock()

    cart = SimpleNamespace(id=1)

    item = SimpleNamespace(
        product_id=1,
        quantity=2
    )

    product = SimpleNamespace(
        id=1,
        category_id=1,
        name="Headphones",
        is_active=True,
        stock_quantity=10,
        price=Decimal("500.00"),
        discount_percentage=Decimal("0.00")
    )

    category = SimpleNamespace(
        id=1,
        is_active=True
    )

    cart_repo = order_service.cart_repository
    order_repo = order_service.order_repository

    monkeypatch.setattr(
        cart_repo, "lock_cart",
        Mock(return_value=cart)
    )

    monkeypatch.setattr(
        order_repo,
        "save_status_history",
        Mock()
    )


    monkeypatch.setattr(
        cart_repo, "find_all_items",
        Mock(return_value=[(item, product, True)])
    )

    monkeypatch.setattr(
        order_repo, "find_by_request",
        Mock(return_value=None)
    )

    monkeypatch.setattr(
        order_repo, "lock_products",
        Mock(return_value={1: product})
    )

    monkeypatch.setattr(
        order_repo, "lock_categories",
        Mock(return_value={1: category})
    )

    def mock_save_order(db, order):
        order.id = 1
        return order

    monkeypatch.setattr(
        order_repo, "save_order",
        mock_save_order
    )

    monkeypatch.setattr(
        order_repo, "save_order_item",
        Mock()
    )

    monkeypatch.setattr(
        order_service.payment_service,
        "process_payment",
        Mock(return_value=SimpleNamespace(
            status="FAILED"
        ))
    )

    request = CheckoutRequest(
        shipping_address="Demo address Hyderabad",
        payment_method="UPI",
        expected_total=Decimal("1000.00")
    )

    with pytest.raises(AppException, match="Payment failed"):

        order_service.place_order(
            db, 1, request, "test-failed-payment"
        )

    db.rollback.assert_called_once()

    db.commit.assert_not_called()
