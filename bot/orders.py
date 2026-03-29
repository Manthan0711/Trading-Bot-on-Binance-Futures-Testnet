from __future__ import annotations

import logging
from typing import Any

from .client import BinanceFuturesTestnetClient


class OrderService:
    def __init__(self, client: BinanceFuturesTestnetClient, logger: logging.Logger) -> None:
        self.client = client
        self.logger = logger

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: str | None = None,
        time_in_force: str = "GTC",
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "newOrderRespType": "RESULT",
        }

        if order_type == "LIMIT":
            payload["price"] = price
            payload["timeInForce"] = time_in_force

        self.logger.info("API request payload: %s", payload)
        response = self.client.create_order(payload)
        self.logger.info("API response: %s", response)
        return response
