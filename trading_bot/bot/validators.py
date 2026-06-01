"""
Input validation for trading bot CLI arguments.
All validators raise ValueError with user-friendly messages on failure.
"""

from decimal import Decimal, InvalidOperation
from typing import Optional

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_MARKET"}  # bonus: STOP_MARKET


def validate_symbol(symbol: str) -> str:
    """
    Ensure the symbol is a non-empty uppercase alphanumeric string.
    Examples: BTCUSDT, ETHUSDT, SOLUSDT
    """
    symbol = symbol.strip().upper()
    if not symbol:
        raise ValueError("Symbol cannot be empty.")
    if not symbol.isalnum():
        raise ValueError(
            f"Symbol '{symbol}' contains invalid characters. "
            "Use only letters and numbers (e.g. BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    """Ensure side is BUY or SELL (case-insensitive)."""
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(
            f"Invalid side '{side}'. Must be one of: {', '.join(sorted(VALID_SIDES))}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    """Ensure order_type is one of the supported types (case-insensitive)."""
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(
            f"Invalid order type '{order_type}'. "
            f"Must be one of: {', '.join(sorted(VALID_ORDER_TYPES))}."
        )
    return order_type


def validate_quantity(quantity: str) -> str:
    """
    Ensure quantity is a positive decimal number.
    Returns it as a string (Binance API expects strings for numeric params).
    """
    try:
        qty = Decimal(str(quantity))
    except InvalidOperation:
        raise ValueError(f"Quantity '{quantity}' is not a valid number.")
    if qty <= 0:
        raise ValueError(f"Quantity must be greater than 0, got {quantity}.")
    return str(qty)


def validate_price(price: Optional[str], order_type: str) -> Optional[str]:
    """
    Validate price based on order type:
      - LIMIT / STOP_MARKET: price must be a positive number.
      - MARKET: price must be None / not supplied.
    Returns price as string or None.
    """
    if order_type == "MARKET":
        if price is not None:
            raise ValueError("Price should not be provided for MARKET orders.")
        return None

    # LIMIT or STOP_MARKET require a price
    if price is None:
        raise ValueError(f"Price is required for {order_type} orders.")
    try:
        p = Decimal(str(price))
    except InvalidOperation:
        raise ValueError(f"Price '{price}' is not a valid number.")
    if p <= 0:
        raise ValueError(f"Price must be greater than 0, got {price}.")
    return str(p)


def validate_stop_price(stop_price: Optional[str], order_type: str) -> Optional[str]:
    """
    Validate stop price for STOP_MARKET orders.
    """
    if order_type != "STOP_MARKET":
        return None
    if stop_price is None:
        raise ValueError("--stop-price is required for STOP_MARKET orders.")
    try:
        sp = Decimal(str(stop_price))
    except InvalidOperation:
        raise ValueError(f"Stop price '{stop_price}' is not a valid number.")
    if sp <= 0:
        raise ValueError(f"Stop price must be greater than 0, got {stop_price}.")
    return str(sp)
