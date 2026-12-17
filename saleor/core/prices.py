from collections.abc import Iterable
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from babel.numbers import get_currency_precision
from prices import Money, TaxedMoney, TaxedMoneyRange

from saleor import settings

if TYPE_CHECKING:
    from django.db.models import Model


# The maximum price value we can save in the database
MAXIMUM_PRICE = (
    10 ** (settings.DEFAULT_MAX_DIGITS - settings.DEFAULT_DECIMAL_PLACES) - 1
)


def quantize_price[PriceType: (TaxedMoney, Money, Decimal, TaxedMoneyRange)](
    price: PriceType, currency: str
) -> PriceType:
    precision = get_currency_precision(currency)
    number_places = Decimal(10) ** -precision
    return price.quantize(number_places)


def split_discount_between_prices(
    prices: list[Decimal], discount: Decimal, currency: str
) -> list[Decimal]:
    """Split the discount proportionally to the prices.

    Every share is rounded to the currency precision and the last one takes what is
    left. A share is adjusted only when it would otherwise be negative, exceed its
    price, or leave more discount than the following prices can cover.

    Each returned share is between zero and its price, and the shares add up to
    the discount. A discount higher than the sum of prices is reduced to that sum.
    """
    total = sum(prices, Decimal(0))
    if not total:
        return [Decimal(0) for _ in prices]

    discount = min(discount, total)
    smallest_unit = Decimal(10) ** -get_currency_precision(currency)
    remaining_discount = discount
    remaining_prices = total
    shares = []
    for price in prices:
        remaining_prices -= price
        share = (price / total * discount).quantize(smallest_unit, ROUND_HALF_UP)
        lowest_share = remaining_discount - remaining_prices
        highest_share = min(price, remaining_discount)
        share = min(max(share, lowest_share), highest_share)
        shares.append(share)
        remaining_discount -= share
    return shares


def quantize_price_fields(model: "Model", fields: Iterable[str], currency: str) -> None:
    for field in fields:
        setattr(
            model, field, quantize_price(getattr(model, field) or Decimal(0), currency)
        )
