from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.repositories import category_repository
from app.models.category import Category

def get_all_categories(db: Session) -> list[Category]:

    return category_repository.find_all(db)

def get_category_by_id(
    db: Session,
    category_id: int
) -> Category:

    category = category_repository.find_by_id(
        db,
        category_id
    )

    if category is None or not category.is_active:
        raise NotFoundException(
            f"Category with ID {category_id} not found"
        )

    return category