from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.exceptions import (
    AppException,
    ConflictException,
    NotFoundException
)

from app.models.order import (
    Order,
    OrderItem,
    OrderStatus
)

from app.schemas.order import CheckoutRequest

from app.repositories import (
    cart_repository,
    order_repository
)

from app.models.payment import (
    PaymentMethod,
    PaymentStatus
)


from app.services import payment_service
from app.utils.pricing import calculate_final_price
from app.services import inventory_service

def build_order_response(db: Session, order: Order):

    return {
        "id": order.id,
        "user_id": order.user_id,
        "shipping_address": order.shipping_address,
        "total_amount": order.total_amount,
        "discount_amount": order.discount_amount,
        "final_amount": order.final_amount,
        "status": order.status,
        "created_at": order.created_at,
        "items": order_repository.find_order_items(
            db, order.id
        ),
        "payment": order_repository.find_payment(
            db, order.id
        )
    }

def place_order(
    db: Session,
    user_id: int,
    request: CheckoutRequest,
    idempotency_key: str
):

    try:

        # 1. Lock customer's cart
        cart = cart_repository.lock_cart(
            db, user_id
        )

        # 2. Check whether request was already processed
        existing = order_repository.find_by_request(
            db, user_id, idempotency_key
        )

        if existing:

            payment = order_repository.find_payment(
                db, existing.id
            )

            if (
                existing.shipping_address
                != request.shipping_address
                or existing.final_amount
                != request.expected_total
                or payment.payment_method
                != request.payment_method.value
            ):
                raise ConflictException(
                    "Idempotency key already used "
                    "for a different request"
                )

            result = build_order_response(db, existing)

            db.commit()

            return result

        if cart is None:

            raise AppException("Cart is empty")

        # 3. Retrieve cart items
        rows = cart_repository.find_all_items(
            db, cart.id
        )

        if not rows:

            raise AppException("Cart is empty")

        cart_items = [
            item for item, _, _ in rows
        ]

        # 4. Lock product records
        product_ids = [
            item.product_id for item in cart_items
        ]

        products = order_repository.lock_products(
            db, product_ids
        )

        category_ids = list({
            product.category_id
            for product in products.values()
        })

        categories = order_repository.lock_categories(
            db, category_ids
        )

        total_amount = Decimal("0.00")
        final_amount = Decimal("0.00")

        order_items = []

        # 5. Validate availability and calculate prices
        for item in cart_items:

            product = products.get(item.product_id)

            if product is None or not product.is_active:

                raise ConflictException(
                    "A product is no longer available"
                )

            category = categories.get(
                product.category_id
            )

            if category is None or not category.is_active:

                raise ConflictException(
                    f"{product.name} is unavailable"
                )

            if product.stock_quantity < item.quantity:

                raise ConflictException(
                    f"Insufficient stock for {product.name}"
                )

            final_price = calculate_final_price(
                product.price,
                product.discount_percentage
            )

            subtotal = final_price * item.quantity

            total_amount += product.price * item.quantity
            final_amount += subtotal

            order_items.append(
                OrderItem(
                    product_id=product.id,
                    product_name=product.name,
                    price=product.price,
                    discount_percentage=
                        product.discount_percentage,
                    final_price=final_price,
                    quantity=item.quantity,
                    subtotal=subtotal
                )
            )

        # 6. Confirm customer-approved total
        if final_amount != request.expected_total:

            raise ConflictException(
                "Cart price has changed. "
                "Review your cart before checkout."
            )

        # 7. Create order
        order = Order(
            user_id=user_id,
            idempotency_key=idempotency_key,
            shipping_address=request.shipping_address,
            total_amount=total_amount,
            discount_amount=total_amount - final_amount,
            final_amount=final_amount,
            status=OrderStatus.CONFIRMED.value
        )

        order_repository.save_order(db, order)

        order_repository.save_status_history(
            db=db,
            order_id=order.id,
            status=OrderStatus.CONFIRMED.value,
            changed_by=user_id,
            remarks="Order placed successfully"
        )

        # 8. Save order items and reduce inventory
        for order_item in order_items:

            order_item.order_id = order.id

            order_repository.save_order_item(
                db, order_item
            )

            product = products[order_item.product_id]

            inventory_service.change_stock(
                db=db,
                product=product,
                quantity_change=-order_item.quantity,
                transaction_type="SALE",
                performed_by=user_id,
                order_id=order.id,
                remarks="Stock reduced after order placement"
            )
        # 9. Simulate payment
        payment = payment_service.process_payment(
            order_id=order.id,
            amount=final_amount,
            payment_method=request.payment_method
        )

        if payment.status == "FAILED":

            raise AppException("Payment failed")

        order_repository.save_payment(db, payment)

        # 10. Clear cart
        cart_repository.clear_items(db, cart.id)

        # 11. Commit all changes together
        db.commit()

        db.refresh(order)

        return build_order_response(db, order)

    except Exception:

        db.rollback()

        raise

def get_order(
    db: Session,
    user_id: int,
    order_id: int
):

    order = order_repository.find_by_id(
        db, order_id
    )

    if order is None or order.user_id != user_id:

        raise NotFoundException("Order not found")

    return build_order_response(db, order)


ALLOWED_TRANSITIONS = {

    OrderStatus.CONFIRMED.value: {
        OrderStatus.PROCESSING.value,
        OrderStatus.CANCELLED.value
    },

    OrderStatus.PROCESSING.value: {
        OrderStatus.SHIPPED.value,
        OrderStatus.CANCELLED.value
    },

    OrderStatus.SHIPPED.value: {
        OrderStatus.DELIVERED.value
    },

    OrderStatus.DELIVERED.value: set(),

    OrderStatus.CANCELLED.value: set()
}

def get_order_history(
    db: Session,
    user_id: int | None = None,
    limit: int = 10,
    offset: int = 0
):

    orders, total = order_repository.find_orders(
        db, user_id, limit, offset
    )

    return {
        "items": orders,
        "total": total,
        "limit": limit,
        "offset": offset,
        "has_more": offset + len(orders) < total
    }

def get_order_tracking(
    db: Session,
    user_id: int,
    order_id: int
):

    order = order_repository.find_by_id(
        db, order_id
    )

    if order is None or order.user_id != user_id:

        raise NotFoundException("Order not found")

    history = order_repository.find_status_history(
        db, order.id
    )

    return {
        "order_id": order.id,
        "current_status": order.status,
        "history": history
    }

def validate_status_transition(
    current_status: str,
    new_status: str
):

    allowed = ALLOWED_TRANSITIONS.get(
        current_status, set()
    )

    if new_status not in allowed:

        raise ConflictException(
            f"Cannot change order status "
            f"from {current_status} to {new_status}"
        )

def restore_inventory(
    db: Session,
    order: Order,
    performed_by: int
):

    items = order_repository.find_order_items(
        db, order.id
    )

    product_ids = [
        item.product_id for item in items
    ]

    products = order_repository.lock_products(
        db, product_ids
    )

    for item in items:

        product = products.get(item.product_id)

        if product is None:

            raise ConflictException(
                "Unable to restore product inventory"
            )

        inventory_service.change_stock(
            db=db,
            product=product,
            quantity_change=item.quantity,
            transaction_type="CANCELLATION",
            performed_by=performed_by,
            order_id=order.id,
            remarks="Stock restored after cancellation"
        )

def apply_status_change(
    db: Session,
    order: Order,
    new_status: OrderStatus,
    changed_by: int,
    remarks: str | None = None
):

    # Repeated status requests have no additional effect
    if order.status == new_status.value:

        return

    validate_status_transition(
        order.status,
        new_status.value
    )

    payment = order_repository.find_payment(
        db, order.id
    )

    if payment is None:

        raise ConflictException(
            "Payment record not found"
        )

    # Cancellation
    if new_status == OrderStatus.CANCELLED:

        restore_inventory(db, order, changed_by)

        if payment.status == PaymentStatus.SUCCESS.value:

            payment.status = PaymentStatus.REFUNDED.value

        elif payment.status == PaymentStatus.PENDING.value:

            payment.status = PaymentStatus.CANCELLED.value

    # Collect simulated COD payment on delivery
    elif new_status == OrderStatus.DELIVERED:

        if (
            payment.payment_method
            == PaymentMethod.COD.value
            and payment.status
            == PaymentStatus.PENDING.value
        ):

            payment.status = PaymentStatus.SUCCESS.value

    order.status = new_status.value

    order_repository.save_status_history(
        db=db,
        order_id=order.id,
        status=new_status.value,
        changed_by=changed_by,
        remarks=remarks
    )

def update_order_status(
    db: Session,
    order_id: int,
    new_status: OrderStatus,
    admin_id: int,
    remarks: str | None = None
):

    try:

        order = order_repository.lock_order(
            db, order_id
        )

        if order is None:

            raise NotFoundException("Order not found")

        apply_status_change(
            db,
            order,
            new_status,
            admin_id,
            remarks
        )

        db.commit()

        return build_order_response(db, order)

    except Exception:

        db.rollback()

        raise

def cancel_order(
    db: Session,
    user_id: int,
    order_id: int,
    reason: str
):

    try:

        order = order_repository.lock_order(
            db, order_id
        )

        if order is None or order.user_id != user_id:

            raise NotFoundException("Order not found")

        apply_status_change(
            db,
            order,
            OrderStatus.CANCELLED,
            user_id,
            reason
        )

        db.commit()

        return build_order_response(db, order)

    except Exception:

        db.rollback()

        raise