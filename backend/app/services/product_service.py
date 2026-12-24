from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.models.product import Product
from app.models.user import User, UserRole
from app.schemas.product import ProductRequest

from app.repositories import product_repository
from app.services import category_service

def get_all_products(db: Session):

    return product_repository.find_all(db)

def get_active_product(
    db: Session,
    product_id: int
) -> Product:

    product = product_repository.find_by_id(
        db, product_id
    )

    if product is None or not product.is_active:

        raise NotFoundException(
            "Product not found"
        )

    return product

def get_product_by_id(
    db: Session,
    product_id: int
):

    product = get_active_product(db, product_id)

    category_service.get_category_by_id(
        db, product.category_id
    )

    return product

def validate_ownership(
    product: Product,
    current_user: User
):

    if current_user.role == UserRole.ADMIN:
        return

    if product.seller_id != current_user.id:

        raise HTTPException(
            status_code=403,
            detail="You cannot manage this product"
        )

def create_product(
    db: Session,
    request: ProductRequest,
    current_user: User
):

    category_service.get_category_by_id(
        db, request.category_id
    )

    product = Product(
        **request.model_dump(),
        seller_id=current_user.id,
        is_active=True
    )

    product_repository.save(db, product)

    db.commit()
    db.refresh(product)

    return product

def update_product(
    db: Session,
    product_id: int,
    request: ProductRequest,
    current_user: User
):

    product = get_active_product(db, product_id)

    validate_ownership(product, current_user)

    category_service.get_category_by_id(
        db, request.category_id
    )

    for field, value in request.model_dump().items():

        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    return product

def delete_product(
    db: Session,
    product_id: int,
    current_user: User
):

    product = get_active_product(db, product_id)

    validate_ownership(product, current_user)

    product.is_active = False

    db.commit()