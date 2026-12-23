from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.category import CategoryResponse
from app.services import category_service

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
        db,
        category_id
    )