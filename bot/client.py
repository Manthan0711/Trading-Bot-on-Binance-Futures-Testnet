from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any
from urllib.parse import urlencode

import requests


class BinanceAPIError(Exception):
    """Raised when Binance API returns an error response."""


class BinanceFuturesTestnetClient:
    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str, timeout: int = 15) -> None:
        if not api_key or not api_secret:
            raise ValueError("API key and API secret are required")

        self.api_key = api_key
        self.api_secret = api_secret
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _sign_params(self, params: dict[str, Any]) -> str:
        query_string = urlencode(params, doseq=True)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return f"{query_string}&signature={signature}"

    def create_order(self, payload: dict[str, Any]) -> dict[str, Any]:
        endpoint = "/fapi/v1/order"
        payload = {**payload, "timestamp": int(time.time() * 1000)}
        signed_query = self._sign_params(payload)
        url = f"{self.BASE_URL}{endpoint}?{signed_query}"

        try:
            response = self.session.post(url, timeout=self.timeout)
        except requests.RequestException as exc:
            raise ConnectionError(f"Network/API connection error: {exc}") from exc

        if response.status_code >= 400:
            detail: str
            try:
                detail = str(response.json())
            except ValueError:
                detail = response.text
            raise BinanceAPIError(
                f"Binance API error {response.status_code}: {detail}"
            )

        try:
            return response.json()
        except ValueError as exc:
            raise BinanceAPIError("Failed to parse Binance API JSON response") from exc
