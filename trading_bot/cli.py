"""
CLI entry point for the Binance Futures Testnet trading bot.

Usage examples
--------------
# Market BUY
python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --qty 0.001

# Limit SELL
python cli.py place-order --symbol BTCUSDT --side SELL --type LIMIT --qty 0.001 --price 100000

# Stop-Market BUY (bonus order type)
python cli.py place-order --symbol BTCUSDT --side BUY --type STOP_MARKET --qty 0.001 --stop-price 95000

# List open orders
python cli.py open-orders --symbol BTCUSDT

# Cancel an order
python cli.py cancel-order --symbol BTCUSDT --order-id 12345678
"""

import os
import sys
import argparse
import textwrap

import requests

# Allow running as `python cli.py` from the project root
sys.path.insert(0, os.path.dirname(__file__))

from bot.logging_config import setup_logging
from bot.client import BinanceFuturesClient, BinanceClientError
from bot.orders import place_order
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)


# Helpers 

def _get_credentials() -> tuple[str, str]:
    """
    Load API key & secret from environment variables.
    Exits with a helpful message if either is missing.
    """
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        print(
            "\nMissing credentials.\n"
            "    Set BINANCE_API_KEY and BINANCE_API_SECRET as environment variables.\n"
            "    Example:\n"
            "      export BINANCE_API_KEY=your_key\n"
            "      export BINANCE_API_SECRET=your_secret\n"
        )
        sys.exit(1)
    return api_key, api_secret


def _divider(width: int = 60) -> str:
    return "─" * width


# Sub-command handlers

def cmd_place_order(args: argparse.Namespace) -> None:
    """Handle the `place-order` sub-command."""
    # --- Validate inputs ---
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.type)
        quantity = validate_quantity(args.qty)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
    except ValueError as exc:
        print(f"\nValidation error: {exc}\n")
        sys.exit(1)
    client = BinanceFuturesClient(api_key, api_secret)

    try:
        place_order(
            client=client,
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price,
        )
    except BinanceClientError as exc:
        print(f"\nAPI error (code {exc.code}): {exc.message}\n")
        sys.exit(1)
    except requests.ConnectionError:
        print("\nNetwork error: Could not reach Binance Testnet. Check your connection.\n")
        sys.exit(1)
    except requests.Timeout:
        print("\nNetwork error: Request timed out.\n")
        sys.exit(1)
    except requests.RequestException as exc:
        print(f"\nHTTP error: {exc}\n")
        sys.exit(1)


def cmd_open_orders(args: argparse.Namespace) -> None:
    """Handle the `open-orders` sub-command."""
    symbol = None
    if args.symbol:
        try:
            symbol = validate_symbol(args.symbol)
        except ValueError as exc:
            print(f"\nValidation error: {exc}\n")
            sys.exit(1)

    api_key, api_secret = _get_credentials()
    client = BinanceFuturesClient(api_key, api_secret)

    try:
        orders = client.get_open_orders(symbol=symbol)
    except BinanceClientError as exc:
        print(f"\nAPI error (code {exc.code}): {exc.message}\n")
        sys.exit(1)
    except requests.RequestException as exc:
        print(f"\nNetwork error: {exc}\n")
        sys.exit(1)

    if not orders:
        print(f"\n  No open orders{' for ' + symbol if symbol else ''}.\n")
        return

    print(f"\n  Open Orders ({len(orders)} found)")
    print(_divider())
    for o in orders:
        print(
            f"  ID={o.get('orderId')}  {o.get('symbol')}  "
            f"{o.get('side')} {o.get('type')}  "
            f"qty={o.get('origQty')}  price={o.get('price')}  "
            f"status={o.get('status')}"
        )
    print(_divider() + "\n")


def cmd_cancel_order(args: argparse.Namespace) -> None:
    """Handle the `cancel-order` sub-command."""
    try:
        symbol = validate_symbol(args.symbol)
    except ValueError as exc:
        print(f"\nValidation error: {exc}\n")
        sys.exit(1)

    api_key, api_secret = _get_credentials()
    client = BinanceFuturesClient(api_key, api_secret)

    try:
        data = client.cancel_order(symbol=symbol, order_id=args.order_id)
    except BinanceClientError as exc:
        print(f"\nAPI error (code {exc.code}): {exc.message}\n")
        sys.exit(1)
    except requests.RequestException as exc:
        print(f"\nNetwork error: {exc}\n")
        sys.exit(1)

    print(f"\n  Order {data.get('orderId')} cancelled — status: {data.get('status')}\n")


# Argument parser 

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet (USDT-M) Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent(
            """
            Examples:
              python cli.py place-order --symbol BTCUSDT --side BUY  --type MARKET --qty 0.001
              python cli.py place-order --symbol BTCUSDT --side SELL --type LIMIT  --qty 0.001 --price 100000
              python cli.py place-order --symbol BTCUSDT --side BUY  --type STOP_MARKET --qty 0.001 --stop-price 95000
              python cli.py open-orders --symbol BTCUSDT
              python cli.py cancel-order --symbol BTCUSDT --order-id 12345678
            """
        ),
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Logging level (default: INFO)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # place-order 
    po = subparsers.add_parser("place-order", help="Place a new futures order")
    po.add_argument("--symbol",     required=True,  help="Trading pair, e.g. BTCUSDT")
    po.add_argument("--side",       required=True,  help="BUY or SELL")
    po.add_argument("--type",       required=True,  help="MARKET | LIMIT | STOP_MARKET")
    po.add_argument("--qty",        required=True,  help="Order quantity")
    po.add_argument("--price",      default=None,   help="Limit price (required for LIMIT)")
    po.add_argument("--stop-price", default=None,   dest="stop_price",
                    help="Stop price (required for STOP_MARKET)")
    po.set_defaults(func=cmd_place_order)

    # open-orders 
    oo = subparsers.add_parser("open-orders", help="List open orders")
    oo.add_argument("--symbol", default=None, help="Filter by symbol (optional)")
    oo.set_defaults(func=cmd_open_orders)

    # cancel-order 
    co = subparsers.add_parser("cancel-order", help="Cancel an open order by ID")
    co.add_argument("--symbol",   required=True, help="Trading pair, e.g. BTCUSDT")
    co.add_argument("--order-id", required=True, type=int, dest="order_id",
                    help="Numeric order ID to cancel")
    co.set_defaults(func=cmd_cancel_order)

    return parser


# Entry point

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    setup_logging(args.log_level)

    args.func(args)


if __name__ == "__main__":
    main()
