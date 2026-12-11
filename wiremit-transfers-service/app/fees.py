from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
MIN_FEE = Decimal("2.00")
FEE_RATE = Decimal("0.03")


def calculate_fee(amount):
    """Calculate a 3% fee with a USD 2 minimum, rounded half-up."""
    amount = Decimal(str(amount)).quantize(CENT, rounding=ROUND_HALF_UP)
    fee = amount * FEE_RATE
    fee = fee.quantize(CENT, rounding=ROUND_HALF_UP)
    if fee < MIN_FEE:
        fee = MIN_FEE
    return fee

# Bug fixes: use 0.03 instead of 0.3; assign = rather than ==; round with ROUND_HALF_UP
# instead of round(); and use Decimal instead of float for money.
