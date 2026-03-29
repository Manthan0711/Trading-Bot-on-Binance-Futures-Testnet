from __future__ import annotations

import json
import os
import time

import streamlit as st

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


def build_mock_response(
    symbol: str,
    side: str,
    order_type: str,
    quantity: str,
    price: str | None,
) -> dict:
    now_ms = int(time.time() * 1000)
    return {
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


def main() -> None:
    st.set_page_config(page_title="Binance Testnet Bot", page_icon="📈", layout="centered")
    st.title("Binance Futures Testnet Bot")
    st.caption("Place MARKET and LIMIT orders using a simple frontend.")

    logger = setup_logging("logs/frontend.log")

    with st.form("order_form"):
        symbol = st.text_input("Symbol", value="BTCUSDT")
        side = st.selectbox("Side", options=["BUY", "SELL"], index=0)
        order_type = st.selectbox("Order Type", options=["MARKET", "LIMIT"], index=0)
        quantity = st.text_input("Quantity", value="0.001")
        price = st.text_input("Price (required for LIMIT)", value="")
        time_in_force = st.selectbox("Time in Force", options=["GTC", "IOC", "FOK"], index=0)
        mock_mode = st.checkbox("Mock mode (no API keys needed)", value=True)
        submitted = st.form_submit_button("Place Order")

    if not submitted:
        return

    try:
        symbol_v = normalize_symbol(symbol)
        side_v = normalize_side(side)
        order_type_v = normalize_order_type(order_type)
        quantity_v = parse_positive_decimal(quantity, "quantity")
        price_v = validate_price_for_type(order_type_v, price.strip() or None)

        order_summary = {
            "symbol": symbol_v,
            "side": side_v,
            "type": order_type_v,
            "quantity": quantity_v,
            "price": price_v,
        }
        st.subheader("Order Request Summary")
        st.json(order_summary)

        if mock_mode:
            logger.info("Frontend mock request: %s", order_summary)
            response = build_mock_response(symbol_v, side_v, order_type_v, quantity_v, price_v)
            logger.info("Frontend mock response: %s", response)
            st.success("Mock order simulated successfully.")
            st.subheader("Order Response")
            st.json(response)
            return

        api_key = os.getenv("BINANCE_API_KEY", "").strip()
        api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
        if not api_key or not api_secret:
            raise ValueError(
                "Missing API credentials. Set BINANCE_API_KEY and BINANCE_API_SECRET."
            )

        client = BinanceFuturesTestnetClient(api_key=api_key, api_secret=api_secret)
        service = OrderService(client=client, logger=logger)
        response = service.place_order(
            symbol=symbol_v,
            side=side_v,
            order_type=order_type_v,
            quantity=quantity_v,
            price=price_v,
            time_in_force=time_in_force,
        )

        st.success("Real order placed on Binance Futures Testnet.")
        st.subheader("Order Response")
        st.json(response)

    except ValueError as exc:
        logger.error("Frontend validation error: %s", exc)
        st.error(f"Validation error: {exc}")
    except BinanceAPIError as exc:
        logger.error("Frontend Binance API error: %s", exc)
        st.error(f"Binance API error: {exc}")
    except ConnectionError as exc:
        logger.error("Frontend network error: %s", exc)
        st.error(f"Network error: {exc}")
    except Exception as exc:
        logger.exception("Frontend unexpected error: %s", exc)
        st.error(f"Unexpected error: {exc}")


if __name__ == "__main__":
    main()
