from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Any
from enum import Enum

from pydantic import (
    BaseModel, ConfigDict,
    Field, computed_field
)

class ProductRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    name: str = Field(min_length=2, max_length=200)

    description: str = Field(
        min_length=1,
        max_length=5000
    )

    brand: str = Field(min_length=1, max_length=100)

    price: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    discount_percentage: Decimal = Field(
        default=Decimal("0"),
        ge=0,
        le=100,
        max_digits=5,
        decimal_places=2
    )

    stock_quantity: int = Field(default=0, ge=0)

    category_id: int = Field(gt=0)

    specifications: dict[str, Any] = Field(
        default_factory=dict
    )

    image_url: str | None = Field(
        default=None,
        max_length=1000
    )

class ProductResponse(ProductRequest):

    id: int
    seller_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def final_price(self) -> Decimal:

        discount = (
            self.price *
            self.discount_percentage / Decimal("100")
        )

        return (self.price - discount).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )



class ProductSort(str, Enum):

    LATEST = "latest"
    PRICE_ASC = "price_asc"
    PRICE_DESC = "price_desc"
    NAME_ASC = "name_asc"

class ProductPageResponse(BaseModel):

    items: list[ProductResponse]
    total: int
    limit: int
    offset: int
    has_more: bool