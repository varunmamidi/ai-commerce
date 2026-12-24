from fastapi import APIRouter, Depends, Path, Response
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.category import (
    CategoryRequest,
    CategoryResponse
)
from app.services import category_service
from app.dependencies.auth import require_roles
from app.models.user import UserRole

router = APIRouter(
    prefix="/categories",
    tags=["Categories"]
)

@router.get(
    "",
    response_model=list[CategoryResponse]
)
def get_categories(
    db: Session = Depends(get_db)
):

    return category_service.get_all_categories(db)

@router.get(
    "/{category_id}",
    response_model=CategoryResponse
)
def get_category(
    category_id: int = Path(gt=0),
    db: Session = Depends(get_db)
):

    return category_service.get_category_by_id(
        db, category_id
    )

@router.post(
    "",
    response_model=CategoryResponse,
    status_code=201,
    dependencies=[
        Depends(require_roles(UserRole.ADMIN))
    ]
)
def create_category(
    request: CategoryRequest,
    db: Session = Depends(get_db)
):

    return category_service.create_category(
        db, request
    )

@router.put(
    "/{category_id}",
    response_model=CategoryResponse,
    dependencies=[
        Depends(require_roles(UserRole.ADMIN))
    ]
)
def update_category(
    request: CategoryRequest,
    category_id: int = Path(gt=0),
    db: Session = Depends(get_db)
):

    return category_service.update_category(
        db, category_id, request
    )

@router.delete(
    "/{category_id}",
    status_code=204,
    dependencies=[
        Depends(require_roles(UserRole.ADMIN))
    ]
)
def delete_category(
    category_id: int = Path(gt=0),
    db: Session = Depends(get_db)
):

    category_service.delete_category(
        db, category_id
    )

    return Response(status_code=204)