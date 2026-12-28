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

from decimal import Decimal
from fastapi import Query

from app.schemas.product import (
    ProductPageResponse,
    ProductSort
)

router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

@router.get(
    "",
    response_model=ProductPageResponse
)
def get_products(

    search: str | None = Query(
        default=None,
        max_length=100
    ),

    category_id: int | None = Query(
        default=None,
        gt=0
    ),

    brand: str | None = Query(
        default=None,
        max_length=100
    ),

    min_price: Decimal | None = Query(
        default=None,
        ge=0
    ),

    max_price: Decimal | None = Query(
        default=None,
        ge=0
    ),

    in_stock: bool | None = Query(
        default=None
    ),

    sort_by: ProductSort = Query(
        default=ProductSort.LATEST
    ),

    limit: int = Query(
        default=10,
        ge=1,
        le=100
    ),

    offset: int = Query(
        default=0,
        ge=0
    ),

    db: Session = Depends(get_db)
):

    return product_service.get_all_products(
        db=db,
        search=search,
        category_id=category_id,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
        sort_by=sort_by,
        limit=limit,
        offset=offset
    )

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