from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.models.product import Product
from app.models.user import User, UserRole
from app.schemas.product import ProductRequest

from app.repositories import product_repository
from app.services import category_service

from decimal import Decimal

from app.core.exceptions import AppException
from app.schemas.product import ProductSort

from app.services import inventory_service
from app.repositories import inventory_repository

def get_all_products(
    db: Session,
    search: str | None = None,
    category_id: int | None = None,
    brand: str | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
    in_stock: bool | None = None,
    sort_by: ProductSort = ProductSort.LATEST,
    limit: int = 10,
    offset: int = 0
):

    if (
        min_price is not None
        and max_price is not None
        and min_price > max_price
    ):
        raise AppException(
            "Minimum price cannot exceed maximum price"
        )

    products, total = product_repository.find_all(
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

    return {
        "items": products,
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": offset + len(products) < total
    }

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

    initial_stock = product.stock_quantity

    product.stock_quantity = 0

    db.flush()

    if initial_stock > 0:

        inventory_service.change_stock(
            db=db,
            product=product,
            quantity_change=initial_stock,
            transaction_type="INITIAL_STOCK",
            performed_by=current_user.id,
            remarks="Initial product inventory"
        )

    db.commit()
    db.refresh(product)

    return product

def update_product(
    db: Session,
    product_id: int,
    request: ProductRequest,
    current_user: User
):

    try:

        product = inventory_repository.lock_product(
            db, product_id
        )

        if product is None or not product.is_active:

            raise NotFoundException("Product not found")

        validate_ownership(product, current_user)

        category_service.get_category_by_id(
            db, request.category_id
        )

        update_data = request.model_dump(
            exclude={"stock_quantity"}
        )

        for field, value in update_data.items():

            setattr(product, field, value)

        db.commit()
        db.refresh(product)

        return product

    except Exception:

        db.rollback()
        raise

def delete_product(
    db: Session,
    product_id: int,
    current_user: User
):

    product = get_active_product(db, product_id)

    validate_ownership(product, current_user)

    product.is_active = False

    db.commit()