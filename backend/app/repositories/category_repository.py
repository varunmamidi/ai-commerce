from sqlalchemy import select, func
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


def find_by_name(
    db: Session,
    name: str
) -> Category | None:

    statement = select(Category).where(
        func.lower(Category.name) == name.lower()
    )

    return db.scalars(statement).first()


def save(db: Session, category: Category):

    db.add(category)

    return category
