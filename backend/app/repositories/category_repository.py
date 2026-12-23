from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.category import Category

def find_all(db: Session) -> list[Category]:

    statement = (
        select(Category)
        .where(Category.is_active.is_(True))
        .order_by(Category.id)
    )

    return list(db.scalars(statement).all())

def find_by_id(
    db: Session,
    category_id: int
) -> Category | None:

    return db.get(Category, category_id)