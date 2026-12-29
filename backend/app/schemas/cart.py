from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

class AddCartItemRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    product_id: int = Field(gt=0)
    quantity: int = Field(default=1, gt=0)

class UpdateCartItemRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    quantity: int = Field(gt=0)

class CartItemResponse(BaseModel):

    product_id: int
    name: str
    image_url: str | None
    price: Decimal
    discount_percentage: Decimal
    final_price: Decimal
    quantity: int
    stock_quantity: int
    subtotal: Decimal
    is_available: bool

class CartResponse(BaseModel):

    cart_id: int | None
    items: list[CartItemResponse]
    total_items: int
    total_amount: Decimal
    discount_amount: Decimal
    final_amount: Decimal
    can_checkout: bool