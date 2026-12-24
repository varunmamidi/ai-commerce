from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.category import Category

def find_all(db: Session) -> list[Product]:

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
        .order_by(Product.id.desc())
    )

    return list(db.scalars(statement).all())

def find_by_id(
    db: Session,
    product_id: int
) -> Product | None:

    return db.get(Product, product_id)

def save(db: Session, product: Product):

    db.add(product)

    return product