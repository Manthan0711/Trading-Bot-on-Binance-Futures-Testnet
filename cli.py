from __future__ import annotations

import argparse
import os
import sys
import time

from bot.client import BinanceAPIError, BinanceFuturesTestnetClient
from bot.logging_config import setup_logging
from bot.orders import OrderService
from bot.validators import (
    normalize_order_type,
    normalize_side,
    normalize_symbol,
    parse_positive_decimal,
    validate_price_for_type,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Place Binance Futures Testnet orders (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading symbol, e.g., BTCUSDT")
    parser.add_argument("--side", required=True, help="BUY or SELL")
    parser.add_argument("--type", required=True, help="MARKET or LIMIT")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", help="Price, required for LIMIT orders")
    parser.add_argument(
        "--time-in-force",
        default="GTC",
        help="Time in force for LIMIT orders (default: GTC)",
    )
    parser.add_argument(
        "--log-file",
        default="logs/trading_bot.log",
        help="Path to log file (default: logs/trading_bot.log)",
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Run without Binance API keys and simulate order placement",
    )
    return parser


def print_order_summary(symbol: str, side: str, order_type: str, quantity: str, price: str | None) -> None:
    print("Order request summary")
    print(f"  Symbol: {symbol}")
    print(f"  Side: {side}")
    print(f"  Type: {order_type}")
    print(f"  Quantity: {quantity}")
    print(f"  Price: {price if price is not None else 'N/A'}")


def print_order_response(response: dict) -> None:
    print("Order response details")
    print(f"  orderId: {response.get('orderId', 'N/A')}")
    print(f"  status: {response.get('status', 'N/A')}")
    print(f"  executedQty: {response.get('executedQty', 'N/A')}")

    avg_price = response.get("avgPrice")
    if not avg_price:
        avg_price = response.get("price") or "N/A"

    print(f"  avgPrice: {avg_price}")


def build_mock_response(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
) -> dict:
    now_ms = int(time.time() * 1000)
    response = {
        "clientOrderId": f"mock-{now_ms}",
        "cumQty": quantity if order_type == "MARKET" else "0",
        "cumQuote": "0",
        "executedQty": quantity if order_type == "MARKET" else "0",
        "orderId": now_ms,
        "avgPrice": price if order_type == "LIMIT" else "0.00",
        "origQty": quantity,
        "price": price or "0",
        "side": side,
        "status": "FILLED" if order_type == "MARKET" else "NEW",
        "symbol": symbol,
        "timeInForce": "GTC",
        "type": order_type,
        "updateTime": now_ms,
    }
    return response


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    logger = setup_logging(args.log_file)

    try:
        symbol = normalize_symbol(args.symbol)
        side = normalize_side(args.side)
        order_type = normalize_order_type(args.type)
        quantity = parse_positive_decimal(args.quantity, "quantity")
        price = validate_price_for_type(order_type, args.price)

        print_order_summary(symbol, side, order_type, quantity, price)

        if args.mock:
            logger.info(
                "Mock mode request payload: %s",
                {
                    "symbol": symbol,
                    "side": side,
                    "type": order_type,
                    "quantity": quantity,
                    "price": price,
                },
            )
            response = build_mock_response(symbol, side, order_type, quantity, price)
            logger.info("Mock mode response: %s", response)
            print_order_response(response)
            print("Success: mock order simulated.")
            return 0

        api_key = os.getenv("BINANCE_API_KEY", "").strip()
        api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
        if not api_key or not api_secret:
            raise ValueError(
                "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET env vars."
            )

        client = BinanceFuturesTestnetClient(api_key=api_key, api_secret=api_secret)
        service = OrderService(client=client, logger=logger)
        response = service.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            time_in_force=args.time_in_force,
        )

        print_order_response(response)
        print("Success: order placed on Binance Futures Testnet.")
        return 0

    except ValueError as exc:
        logger.error("Validation error: %s", exc)
        print(f"Failure: {exc}")
        return 2
    except BinanceAPIError as exc:
        logger.error("Binance API error: %s", exc)
        print(f"Failure: {exc}")
        return 3
    except ConnectionError as exc:
        logger.error("Network error: %s", exc)
        print(f"Failure: {exc}")
        return 4
    except Exception as exc:  # Safety net for unexpected runtime errors.
        logger.exception("Unexpected error: %s", exc)
        print(f"Failure: unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
