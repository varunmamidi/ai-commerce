from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.models.order import OrderStatus
from app.models.payment import PaymentMethod, PaymentStatus

class CheckoutRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    shipping_address: str = Field(
        min_length=10,
        max_length=1000
    )

    payment_method: PaymentMethod

    expected_total: Decimal = Field(
        ge=0,
        max_digits=14,
        decimal_places=2
    )

class OrderItemResponse(BaseModel):

    product_id: int
    product_name: str
    price: Decimal
    discount_percentage: Decimal
    final_price: Decimal
    quantity: int
    subtotal: Decimal

    model_config = ConfigDict(from_attributes=True)

class PaymentResponse(BaseModel):

    transaction_id: str
    amount: Decimal
    payment_method: PaymentMethod
    status: PaymentStatus

    model_config = ConfigDict(from_attributes=True)

class OrderResponse(BaseModel):

    id: int
    user_id: int
    shipping_address: str
    total_amount: Decimal
    discount_amount: Decimal
    final_amount: Decimal
    status: OrderStatus
    created_at: datetime
    items: list[OrderItemResponse]
    payment: PaymentResponse



class OrderStatusUpdateRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    status: OrderStatus

    remarks: str | None = Field(
        default=None,
        max_length=500
    )

class CancelOrderRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    reason: str = Field(
        min_length=3,
        max_length=500
    )

class OrderStatusHistoryResponse(BaseModel):

    status: OrderStatus
    remarks: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class OrderTrackingResponse(BaseModel):

    order_id: int
    current_status: OrderStatus
    history: list[OrderStatusHistoryResponse]

class OrderSummaryResponse(BaseModel):

    id: int
    user_id: int
    final_amount: Decimal
    status: OrderStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class OrderPageResponse(BaseModel):

    items: list[OrderSummaryResponse]
    total: int
    limit: int
    offset: int
    has_more: bool