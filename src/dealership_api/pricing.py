from decimal import Decimal, ROUND_HALF_UP

PURCHASE_MARKUP_MULTIPLIER = Decimal("1.10")
MAX_MARKET_PRICE_EXCESS = Decimal("100000")
MAX_MONEY_AMOUNT = Decimal("9999999999.99")

def calculate_listing_price(
        purchase_price: Decimal,
        preparation_cost: Decimal
) -> Decimal:
    result = purchase_price * PURCHASE_MARKUP_MULTIPLIER + preparation_cost
    return result.quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def is_listing_price_allowed(
        listing_price: Decimal,
        market_price: Decimal
) -> bool:
    return listing_price <= market_price + MAX_MARKET_PRICE_EXCESS


def is_sale_price_allowed(
        sale_price: Decimal,
        listing_price: Decimal,
        purchase_price: Decimal,
        preparation_cost: Decimal
) -> bool:
    return purchase_price + preparation_cost <= sale_price <= listing_price


def calculate_profit_margin(
        gross_profit: Decimal,
        revenue: Decimal
) -> Decimal:
    if revenue == Decimal("0.00"):
        return Decimal("0.00")

    profit_margin = (gross_profit / revenue) * 100

    return profit_margin.quantize(
        Decimal("0.00"),
        rounding=ROUND_HALF_UP
    )