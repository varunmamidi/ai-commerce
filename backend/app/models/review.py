from datetime import datetime

from sqlalchemy import (
    Integer, String, Text, ForeignKey,
    DateTime, CheckConstraint,
    UniqueConstraint, func
)

from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class Review(Base):

    __tablename__ = "reviews"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "product_id",
            name="uq_user_product_review"
        ),
        CheckConstraint(
            "rating >= 1 AND rating <= 5",
            name="ck_review_rating"
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False,
        index=True
    )

    rating: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    title: Mapped[str] = mapped_column(
        String(200), nullable=False
    )

    comment: Mapped[str] = mapped_column(
        Text, nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )