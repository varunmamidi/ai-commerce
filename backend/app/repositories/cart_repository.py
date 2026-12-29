from sqlalchemy import select, delete
from sqlalchemy.orm import Session
from sqlalchemy.dialects.postgresql import insert

from app.models.cart import Cart, CartItem
from app.models.product import Product
from app.models.category import Category

def find_cart(db: Session, user_id: int):

    statement = select(Cart).where(
        Cart.user_id == user_id
    )

    return db.scalar(statement)

def get_or_create_cart(db: Session, user_id: int):

    statement = (
        insert(Cart)
        .values(user_id=user_id)
        .on_conflict_do_nothing(
            index_elements=["user_id"]
        )
    )

    db.execute(statement)

    return lock_cart(db, user_id)

def lock_cart(db: Session, user_id: int):

    statement = (
        select(Cart)
        .where(Cart.user_id == user_id)
        .with_for_update()
    )

    return db.scalar(statement)

def find_item(
    db: Session,
    cart_id: int,
    product_id: int
):

    statement = select(CartItem).where(
        CartItem.cart_id == cart_id,
        CartItem.product_id == product_id
    )

    return db.scalar(statement)

def find_all_items(db: Session, cart_id: int):

    statement = (
        select(CartItem, Product, Category.is_active)
        .join(
            Product,
            CartItem.product_id == Product.id
        )
        .join(
            Category,
            Product.category_id == Category.id
        )
        .where(CartItem.cart_id == cart_id)
        .order_by(CartItem.id)
    )

    return db.execute(statement).all()

def save_item(db: Session, item: CartItem):

    db.add(item)

    return item

def delete_item(db: Session, item: CartItem):

    db.delete(item)

def clear_items(db: Session, cart_id: int):

    statement = delete(CartItem).where(
        CartItem.cart_id == cart_id
    )

    db.execute(statement)