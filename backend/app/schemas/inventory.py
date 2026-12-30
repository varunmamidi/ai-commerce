from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

class StockAdjustmentRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    product_id: int = Field(gt=0)

    transaction_type: Literal["STOCK_IN", "STOCK_OUT"]

    quantity: int = Field(gt=0, le=1000000)

    remarks: str = Field(
        min_length=3,
        max_length=500
    )

class InventoryTransactionResponse(BaseModel):

    id: int
    product_id: int
    transaction_type: str
    quantity_change: int
    previous_stock: int
    current_stock: int
    performed_by: int
    order_id: int | None
    remarks: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LowStockResponse(BaseModel):

    id: int
    name: str
    stock_quantity: int

    model_config = ConfigDict(from_attributes=True)