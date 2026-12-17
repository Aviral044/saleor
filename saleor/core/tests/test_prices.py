from decimal import Decimal

import pytest

from ..prices import split_discount_between_prices


@pytest.mark.parametrize(
    ("_case", "currency", "prices", "discount", "expected_shares"),
    [
        ("no prices", "USD", [], "1.00", []),
        ("zero prices", "USD", ["0.00", "0.00"], "1.00", ["0", "0"]),
        ("zero discount", "USD", ["1.00", "2.00"], "0", ["0", "0"]),
        ("single price", "USD", ["10.00"], "1.23", ["1.23"]),
        ("exact shares", "USD", ["10.00", "30.00"], "4.00", ["1.00", "3.00"]),
        (
            "last share takes the remainder",
            "USD",
            ["1.00", "2.00", "4.00"],
            "1.00",
            ["0.14", "0.29", "0.57"],
        ),
        (
            "shares rounded up do not exceed the discount",
            "USD",
            ["1.00", "1.00", "1.00", "1.00", "1.00"],
            "0.03",
            ["0.01", "0.01", "0.01", "0.00", "0.00"],
        ),
        (
            "shares rounded down do not leave more than the last price",
            "USD",
            ["1.00", "1.00", "1.00", "1.00", "0.01"],
            "3.98",
            ["0.99", "0.99", "0.99", "1.00", "0.01"],
        ),
        ("whole discount", "USD", ["0.01", "1.00"], "1.01", ["0.01", "1.00"]),
        ("discount above total", "USD", ["1.00", "2.00"], "5.00", ["1.00", "2.00"]),
        ("currency without decimals", "JPY", ["10", "10", "10"], "5", ["2", "2", "1"]),
        (
            "currency with three decimals",
            "KWD",
            ["1.000", "1.000", "1.000"],
            "0.100",
            ["0.033", "0.033", "0.034"],
        ),
        (
            "discount more precise than the currency",
            "USD",
            ["1.00", "1.00", "1.00"],
            "0.025",
            ["0.01", "0.01", "0.005"],
        ),
        (
            "prices more precise than the currency",
            "USD",
            ["0.333", "0.333", "0.333"],
            "0.999",
            ["0.333", "0.333", "0.333"],
        ),
    ],
)
def test_split_discount_between_prices(
    _case, currency, prices, discount, expected_shares
):
    # when
    shares = split_discount_between_prices(
        [Decimal(price) for price in prices], Decimal(discount), currency
    )

    # then
    assert shares == [Decimal(share) for share in expected_shares]
