"""
Low-level Binance Futures Testnet client.
Handles authentication (HMAC-SHA256), request signing, and raw HTTP calls.
"""

import hashlib
import hmac
import logging
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

logger = logging.getLogger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error response."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"Binance API error {code}: {message}")


class BinanceFuturesClient:
    """
    Minimal Binance USDT-M Futures Testnet REST client.

    Responsibilities:
      - Signs every private request with HMAC-SHA256.
      - Logs all outgoing requests and incoming responses.
      - Raises BinanceClientError on API-level errors.
      - Raises requests.RequestException on network failures.
    """

    def __init__(self, api_key: str, api_secret: str, timeout: int = 10):
        self.api_key = api_key
        self.api_secret = api_secret
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.info("BinanceFuturesClient initialised (testnet).")

    # Internal helpers

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Append a HMAC-SHA256 signature to a params dict."""
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _timestamp(self) -> int:
        """Return current UTC timestamp in milliseconds."""
        return int(time.time() * 1000)

    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Parse response; raise BinanceClientError on non-2xx or error body."""
        logger.debug("HTTP %s %s", response.status_code, response.url)
        logger.debug("Response body: %s", response.text[:2000])  

        try:
            data = response.json()
        except ValueError:
            response.raise_for_status()
            return {}

     
        if isinstance(data, dict) and "code" in data and data["code"] < 0:
            logger.error(
                "API error — code=%s msg=%s", data.get("code"), data.get("msg")
            )
            raise BinanceClientError(data["code"], data.get("msg", "Unknown error"))

        response.raise_for_status()
        return data


    def get_server_time(self) -> Dict[str, Any]:
        """Ping /fapi/v1/time to verify connectivity."""
        url = f"{BASE_URL}/fapi/v1/time"
        logger.info("GET %s", url)
        resp = self._session.get(url, timeout=self.timeout)
        return self._handle_response(resp)

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: str,
        price: Optional[str] = None,
        stop_price: Optional[str] = None,
        time_in_force: str = "GTC",
    ) -> Dict[str, Any]:
        """
        POST /fapi/v1/order — place a new futures order.

        Parameters
        ----------
        symbol       : Trading pair, e.g. "BTCUSDT"
        side         : "BUY" or "SELL"
        order_type   : "MARKET", "LIMIT", or "STOP_MARKET"
        quantity     : Order quantity as string
        price        : Required for LIMIT / STOP_MARKET
        stop_price   : Required for STOP_MARKET
        time_in_force: "GTC" (default), "IOC", "FOK" — used for LIMIT only
        """
        url = f"{BASE_URL}/fapi/v1/order"

        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
            "timestamp": self._timestamp(),
        }

        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = time_in_force

        if order_type == "STOP_MARKET":
            params["stopPrice"] = stop_price

        params = self._sign(params)

        logger.info(
            "Placing order — symbol=%s side=%s type=%s qty=%s price=%s stopPrice=%s",
            symbol,
            side,
            order_type,
            quantity,
            price,
            stop_price,
        )
        logger.debug("Full request params (redacted sig): %s", {k: v for k, v in params.items() if k != "signature"})

        resp = self._session.post(url, data=params, timeout=self.timeout)
        data = self._handle_response(resp)

        logger.info(
            "Order placed — orderId=%s status=%s executedQty=%s avgPrice=%s",
            data.get("orderId"),
            data.get("status"),
            data.get("executedQty"),
            data.get("avgPrice"),
        )
        return data

    def get_open_orders(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """GET /fapi/v1/openOrders — list open orders (optionally filtered by symbol)."""
        url = f"{BASE_URL}/fapi/v1/openOrders"
        params: Dict[str, Any] = {"timestamp": self._timestamp()}
        if symbol:
            params["symbol"] = symbol
        params = self._sign(params)
        logger.info("Fetching open orders (symbol=%s)", symbol or "ALL")
        resp = self._session.get(url, params=params, timeout=self.timeout)
        return self._handle_response(resp)

    def cancel_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """DELETE /fapi/v1/order — cancel a specific order by ID."""
        url = f"{BASE_URL}/fapi/v1/order"
        params: Dict[str, Any] = {
            "symbol": symbol,
            "orderId": order_id,
            "timestamp": self._timestamp(),
        }
        params = self._sign(params)
        logger.info("Cancelling orderId=%s on %s", order_id, symbol)
        resp = self._session.delete(url, params=params, timeout=self.timeout)
        data = self._handle_response(resp)
        logger.info("Order %s cancelled — status=%s", order_id, data.get("status"))
        return data
