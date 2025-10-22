from __future__ import annotations

import hashlib
import hmac
import logging
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional

import requests


_LOGGER = logging.getLogger(__name__)


@dataclass
class MexcClient:
    """Minimal MEXC spot REST client supporting signed requests."""

    api_key: str
    api_secret: str
    base_url: str = "https://api.mexc.com"
    recv_window: int = 5_000

    def _headers(self) -> Dict[str, str]:
        return {"X-MEXC-APIKEY": self.api_key}

    def _sign(self, params: Dict[str, Any]) -> str:
        query = "&".join(f"{key}={params[key]}" for key in sorted(params))
        signature = hmac.new(
            self.api_secret.encode("utf-8"), query.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        return signature

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        signed: bool = False,
    ) -> Any:
        url = f"{self.base_url}{path}"
        params = params or {}

        if signed:
            params.setdefault("timestamp", int(time.time() * 1000))
            params.setdefault("recvWindow", self.recv_window)
            params["signature"] = self._sign(params)
            headers = self._headers()
        else:
            headers = None

        _LOGGER.debug("Request %s %s params=%s", method, url, params)

        response = requests.request(method, url, params=params, headers=headers, timeout=10)
        if response.status_code != 200:
            _LOGGER.error(
                "MEXC API error: status=%s body=%s", response.status_code, response.text
            )
            raise RuntimeError(
                f"MEXC API error {response.status_code}: {response.text}"
            )
        if response.headers.get("Content-Type", "").startswith("application/json"):
            return response.json()
        return response.text

    # Public endpoints
    def get_ticker(self, symbol: str) -> Dict[str, Any]:
        return self._request("GET", "/api/v3/ticker/24hr", {"symbol": symbol})

    def get_price(self, symbol: str) -> float:
        data = self._request("GET", "/api/v3/ticker/price", {"symbol": symbol})
        return float(data["price"])

    def get_klines(self, symbol: str, interval: str, limit: int = 100) -> Any:
        params = {"symbol": symbol, "interval": interval, "limit": limit}
        return self._request("GET", "/api/v3/klines", params)

    # Private endpoints
    def get_account_info(self) -> Dict[str, Any]:
        return self._request("GET", "/api/v3/account", signed=True)

    def create_market_order(
        self,
        symbol: str,
        side: str,
        quote_quantity: Optional[float] = None,
        base_quantity: Optional[float] = None,
    ) -> Dict[str, Any]:
        if quote_quantity is None and base_quantity is None:
            raise ValueError("Either quote_quantity or base_quantity must be provided")
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side.upper(),
            "type": "MARKET",
        }
        if quote_quantity is not None:
            params["quoteOrderQty"] = f"{quote_quantity:.8f}"
        if base_quantity is not None:
            params["quantity"] = f"{base_quantity:.8f}"
        return self._request("POST", "/api/v3/order", params, signed=True)

    def cancel_all_orders(self, symbol: str) -> Dict[str, Any]:
        return self._request("DELETE", "/api/v3/openOrders", {"symbol": symbol}, signed=True)
