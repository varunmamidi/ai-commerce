from datetime import datetime

from sqlalchemy import (
    Integer, String, Text, ForeignKey,
    DateTime, CheckConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class InventoryTransaction(Base):

    __tablename__ = "inventory_transactions"

    __table_args__ = (
        CheckConstraint(
            "quantity_change <> 0",
            name="ck_inventory_change"
        ),
        CheckConstraint(
            "previous_stock >= 0 AND current_stock >= 0",
            name="ck_inventory_stock"
        ),
        CheckConstraint(
            "current_stock = previous_stock + quantity_change",
            name="ck_inventory_balance"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False,
        index=True
    )

    transaction_type: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    quantity_change: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    previous_stock: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    current_stock: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    performed_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    order_id: Mapped[int | None] = mapped_column(
        ForeignKey("orders.id"),
        nullable=True
    )

    remarks: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )