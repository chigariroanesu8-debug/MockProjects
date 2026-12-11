import pytest
from decimal import Decimal

from app.fees import calculate_fee


@pytest.mark.parametrize("amount,expected", [
    ("10.00", "2.00"),
    ("50.00", "2.00"),
    ("66.67", "2.00"),
    ("100.00", "3.00"),
    ("1000.00", "30.00"),
    ("200.00", "6.00"),
])
def test_calculate_fee(amount, expected):
    assert calculate_fee(Decimal(amount)) == Decimal(expected)


def test_fee_rounds_half_up():
    assert calculate_fee(Decimal("33.35")) == Decimal("2.00")
    assert calculate_fee(Decimal("66.68")) == Decimal("2.00")
    assert calculate_fee(Decimal("100.01")) == Decimal("3.00")
