from decimal import Decimal

from sqlalchemy import select, func, or_
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.category import Category
from app.schemas.product import ProductSort

def find_all(
    db: Session,
    search: str | None = None,
    category_id: int | None = None,
    brand: str | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    in_stock: bool | None = None,
    sort_by: ProductSort = ProductSort.LATEST,
    limit: int = 10,
    offset: int = 0
):

    final_price = func.round(
        Product.price * (
            1 - Product.discount_percentage / 100
        ),
        2
    )

    statement = (
        select(Product)
        .join(
            Category,
            Product.category_id == Category.id
        )
        .where(
            Product.is_active.is_(True),
            Category.is_active.is_(True)
        )
    )

    # Search by name, brand or description
    if search:
        keyword = f"%{search}%"

        statement = statement.where(
            or_(
                Product.name.ilike(keyword),
                Product.brand.ilike(keyword),
                Product.description.ilike(keyword)
            )
        )

    # Category filter
    if category_id is not None:
        statement = statement.where(
            Product.category_id == category_id
        )

    # Brand filter
    if brand:
        statement = statement.where(
            func.lower(Product.brand) == brand.lower()
        )

    # Price filters
    if min_price is not None:
        statement = statement.where(
            final_price >= min_price
        )

    if max_price is not None:
        statement = statement.where(
            final_price <= max_price
        )

    # Availability filter
    if in_stock is True:
        statement = statement.where(
            Product.stock_quantity > 0
        )

    elif in_stock is False:
        statement = statement.where(
            Product.stock_quantity == 0
        )

    # Count all matching products
    count_statement = select(
        func.count()
    ).select_from(statement.subquery())

    total = db.scalar(count_statement) or 0

    # Sorting
    if sort_by == ProductSort.PRICE_ASC:
        statement = statement.order_by(
            final_price.asc(),
            Product.id.asc()
        )

    elif sort_by == ProductSort.PRICE_DESC:
        statement = statement.order_by(
            final_price.desc(),
            Product.id.asc()
        )

    elif sort_by == ProductSort.NAME_ASC:
        statement = statement.order_by(
            func.lower(Product.name).asc(),
            Product.id.asc()
        )

    else:
        statement = statement.order_by(
            Product.created_at.desc(),
            Product.id.desc()
        )

    # Pagination
    statement = statement.limit(limit).offset(offset)

    products = list(db.scalars(statement).all())

    return products, total

def find_by_id(
    db: Session,
    product_id: int
) -> Product | None:

    return db.get(Product, product_id)

def save(db: Session, product: Product):

    db.add(product)

    return product