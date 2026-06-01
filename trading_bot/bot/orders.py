"""
Order placement logic — sits between the CLI and the raw HTTP client.
Formats request summaries and response output for display.
"""

import logging
from typing import Optional

from .client import BinanceFuturesClient

logger = logging.getLogger("trading_bot.orders")


def _print_divider(char: str = "─", width: int = 60) -> None:
    print(char * width)


def _print_order_request(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str],
    stop_price: Optional[str],
) -> None:
    """Pretty-print the order request summary to stdout."""
    _print_divider()
    print("  ORDER REQUEST SUMMARY")
    _print_divider()
    print(f"  Symbol     : {symbol}")
    print(f"  Side       : {side}")
    print(f"  Type       : {order_type}")
    print(f"  Quantity   : {quantity}")
    if price:
        print(f"  Price      : {price} USDT")
    if stop_price:
        print(f"  Stop Price : {stop_price} USDT")
    _print_divider()
    print()


def _print_order_response(data: dict) -> None:
    """Pretty-print order response fields to stdout."""
    _print_divider()
    print("  ORDER RESPONSE")
    _print_divider()
    print(f"  Order ID   : {data.get('orderId', 'N/A')}")
    print(f"  Symbol     : {data.get('symbol', 'N/A')}")
    print(f"  Side       : {data.get('side', 'N/A')}")
    print(f"  Type       : {data.get('type', 'N/A')}")
    print(f"  Status     : {data.get('status', 'N/A')}")
    print(f"  Quantity   : {data.get('origQty', 'N/A')}")
    print(f"  Executed   : {data.get('executedQty', '0')}")

    avg_price = data.get("avgPrice", "0")
    if avg_price and float(avg_price) > 0:
        print(f"  Avg Price  : {avg_price} USDT")

    price = data.get("price", "0")
    if price and float(price) > 0:
        print(f"  Limit Price: {price} USDT")

    stop_price = data.get("stopPrice", "0")
    if stop_price and float(stop_price) > 0:
        print(f"  Stop Price : {stop_price} USDT")

    print(f"  Time in F  : {data.get('timeInForce', 'N/A')}")
    print(f"  Client OID : {data.get('clientOrderId', 'N/A')}")
    _print_divider()
    print()


def place_order(
    client: BinanceFuturesClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: Optional[str] = None,
    stop_price: Optional[str] = None,
) -> dict:
    """
    Coordinate order placement:
      1. Print request summary.
      2. Send to Binance via client.
      3. Print response details.
      4. Return raw response dict.
    """
    _print_order_request(symbol, side, order_type, quantity, price, stop_price)

    try:
        data = client.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
        _print_order_response(data)
        print(f"  Order placed successfully! (orderId: {data.get('orderId')})\n")
        return data

    except Exception:
        # Let CLI layer handle printing the error; just re-raise
        raise
