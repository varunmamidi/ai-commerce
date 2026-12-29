from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.exceptions import (
    AppException,
    NotFoundException
)
from app.models.cart import CartItem
from app.repositories import cart_repository
from app.services import product_service
from app.utils.pricing import calculate_final_price

def get_cart(db: Session, user_id: int):

    cart = cart_repository.find_cart(db, user_id)

    items = []
    total_items = 0
    total_amount = Decimal("0.00")
    final_amount = Decimal("0.00")

    if cart:

        rows = cart_repository.find_all_items(
            db, cart.id
        )

        for item, product, category_active in rows:

            final_price = calculate_final_price(
                product.price,
                product.discount_percentage
            )

            subtotal = final_price * item.quantity

            is_available = (
                product.is_active
                and category_active
                and product.stock_quantity >= item.quantity
            )

            items.append({
                "product_id": product.id,
                "name": product.name,
                "image_url": product.image_url,
                "price": product.price,
                "discount_percentage":
                    product.discount_percentage,
                "final_price": final_price,
                "quantity": item.quantity,
                "stock_quantity": product.stock_quantity,
                "subtotal": subtotal,
                "is_available": is_available
            })

            total_items += item.quantity

            total_amount += (
                product.price * item.quantity
            )

            final_amount += subtotal

    return {
        "cart_id": cart.id if cart else None,
        "items": items,
        "total_items": total_items,
        "total_amount": total_amount,
        "discount_amount": total_amount - final_amount,
        "final_amount": final_amount,
        "can_checkout": bool(items) and all(
            item["is_available"] for item in items
        )
    }

def validate_stock(product, quantity: int):

    if quantity > product.stock_quantity:

        raise AppException(
            f"Only {product.stock_quantity} units available"
        )

def add_item(
    db: Session,
    user_id: int,
    product_id: int,
    quantity: int
):

    cart = cart_repository.get_or_create_cart(
        db, user_id
    )

    product = product_service.get_product_by_id(
        db, product_id
    )

    item = cart_repository.find_item(
        db, cart.id, product_id
    )

    if item:

        new_quantity = item.quantity + quantity

        validate_stock(product, new_quantity)

        item.quantity = new_quantity

    else:

        validate_stock(product, quantity)

        item = CartItem(
            cart_id=cart.id,
            product_id=product_id,
            quantity=quantity
        )

        cart_repository.save_item(db, item)

    db.commit()

    return get_cart(db, user_id)

def update_item(
    db: Session,
    user_id: int,
    product_id: int,
    quantity: int
):

    cart = cart_repository.lock_cart(db, user_id)

    if cart is None:
        raise NotFoundException("Cart not found")

    item = cart_repository.find_item(
        db, cart.id, product_id
    )

    if item is None:
        raise NotFoundException("Cart item not found")

    product = product_service.get_product_by_id(
        db, product_id
    )

    validate_stock(product, quantity)

    item.quantity = quantity

    db.commit()

    return get_cart(db, user_id)

def remove_item(
    db: Session,
    user_id: int,
    product_id: int
):

    cart = cart_repository.lock_cart(db, user_id)

    if cart is None:
        raise NotFoundException("Cart not found")

    item = cart_repository.find_item(
        db, cart.id, product_id
    )

    if item is None:
        raise NotFoundException("Cart item not found")

    cart_repository.delete_item(db, item)

    db.commit()

    return get_cart(db, user_id)

def clear_cart(db: Session, user_id: int):

    cart = cart_repository.lock_cart(db, user_id)

    if cart:

        cart_repository.clear_items(db, cart.id)

        db.commit()

    return get_cart(db, user_id)