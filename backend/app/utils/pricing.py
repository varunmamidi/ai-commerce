from decimal import Decimal, ROUND_HALF_UP

def calculate_final_price(
    price: Decimal,
    discount_percentage: Decimal
) -> Decimal:

    return (
        price * (
            Decimal("1")
            - discount_percentage / Decimal("100")
        )
    ).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )