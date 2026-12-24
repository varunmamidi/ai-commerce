from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import (
    NotFoundException,
    ConflictException
)
from app.repositories import category_repository
from app.models.category import Category
from app.schemas.category import CategoryRequest

def get_all_categories(db: Session):

    return category_repository.find_all(db)

def get_category_by_id(
    db: Session,
    category_id: int
):

    category = category_repository.find_by_id(
        db, category_id
    )

    if category is None or not category.is_active:
        raise NotFoundException(
            f"Category with ID {category_id} not found"
        )

    return category

def create_category(
    db: Session,
    request: CategoryRequest
):

    existing = category_repository.find_by_name(
        db, request.name
    )

    if existing:
        raise ConflictException(
            "Category already exists"
        )

    category = Category(
        name=request.name,
        description=request.description,
        is_active=True
    )

    category_repository.save(db, category)

    commit_changes(db)

    db.refresh(category)

    return category

def update_category(
    db: Session,
    category_id: int,
    request: CategoryRequest
):

    category = get_category_by_id(db, category_id)

    existing = category_repository.find_by_name(
        db, request.name
    )

    if existing and existing.id != category_id:
        raise ConflictException(
            "Category name already exists"
        )

    category.name = request.name
    category.description = request.description

    commit_changes(db)

    db.refresh(category)

    return category

def delete_category(
    db: Session,
    category_id: int
):

    category = get_category_by_id(db, category_id)

    category.is_active = False

    commit_changes(db)

def commit_changes(db: Session):

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        raise ConflictException(
            "Category violates a database constraint"
        ) from exc