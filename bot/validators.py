from decimal import Decimal, InvalidOperation


VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT"}


def normalize_symbol(symbol: str) -> str:
    normalized = symbol.strip().upper()
    if not normalized.isalnum() or len(normalized) < 6:
        raise ValueError("symbol must be alphanumeric and look like BTCUSDT")
    return normalized


def normalize_side(side: str) -> str:
    normalized = side.strip().upper()
    if normalized not in VALID_SIDES:
        raise ValueError("side must be BUY or SELL")
    return normalized


def normalize_order_type(order_type: str) -> str:
    normalized = order_type.strip().upper()
    if normalized not in VALID_ORDER_TYPES:
        raise ValueError("order type must be MARKET or LIMIT")
    return normalized


def parse_positive_decimal(value: str, field_name: str) -> str:
    try:
        decimal_value = Decimal(value)
    except (InvalidOperation, TypeError) as exc:
        raise ValueError(f"{field_name} must be a valid number") from exc

    if decimal_value <= 0:
        raise ValueError(f"{field_name} must be greater than 0")

    return format(decimal_value.normalize(), "f")


def validate_price_for_type(order_type: str, price: str | None) -> str | None:
    if order_type == "LIMIT":
        if price is None:
            raise ValueError("price is required for LIMIT orders")
        return parse_positive_decimal(price, "price")

    if price is not None:
        raise ValueError("price should not be provided for MARKET orders")

    return None
