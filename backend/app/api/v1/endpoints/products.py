from fastapi import APIRouter, Depends, Path, Response
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.dependencies.auth import require_roles
from app.models.user import User, UserRole
from app.schemas.product import (
    ProductRequest,
    ProductResponse
)
from app.services import product_service

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

@router.get(
    "",
    response_model=list[ProductResponse]
)
def get_products(
    db: Session = Depends(get_db)
):

    return product_service.get_all_products(db)

@router.get(
    "/{product_id}",
    response_model=ProductResponse
)
def get_product(
    product_id: int = Path(gt=0),
    db: Session = Depends(get_db)
):

    return product_service.get_product_by_id(
        db, product_id
    )

@router.post(
    "",
    response_model=ProductResponse,
    status_code=201
)
def create_product(
    request: ProductRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.SELLER, UserRole.ADMIN)
    )
):

    return product_service.create_product(
        db, request, current_user
    )

@router.put(
    "/{product_id}",
    response_model=ProductResponse
)
def update_product(
    request: ProductRequest,
    product_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.SELLER, UserRole.ADMIN)
    )
):

    return product_service.update_product(
        db, product_id, request, current_user
    )

@router.delete(
    "/{product_id}",
    status_code=204
)
def delete_product(
    product_id: int = Path(gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.SELLER, UserRole.ADMIN)
    )
):

    product_service.delete_product(
        db, product_id, current_user
    )

    return Response(status_code=204)