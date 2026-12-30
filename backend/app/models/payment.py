from datetime import datetime
from decimal import Decimal
from enum import Enum

from sqlalchemy import (
    Integer, String, Numeric,
    ForeignKey, DateTime, func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class PaymentMethod(str, Enum):

    UPI = "UPI"
    CARD = "CARD"
    COD = "COD"

class PaymentStatus(str, Enum):

    SUCCESS = "SUCCESS"
    PENDING = "PENDING"
    FAILED = "FAILED"
    REFUNDED = "REFUNDED"
    CANCELLED = "CANCELLED"

class Payment(Base):

    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey("orders.id"),
        unique=True,
        nullable=False
    )

    transaction_id: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    amount: Mapped[Decimal] = mapped_column(
        Numeric(14, 2), nullable=False
    )

    payment_method: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )