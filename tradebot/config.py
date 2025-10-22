from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class BotConfig:
    """Runtime configuration for the trading bot."""

    api_key: str
    api_secret: str
    symbol: str = "BTCUSDT"
    investment_eur: float = 100.0
    fast_window: int = 5
    slow_window: int = 20
    kline_interval: str = "1m"
    recv_window: int = 5_000
    base_url: str = "https://api.mexc.com"

    eur_usdt_symbol: str = "EURUSDT"
    min_notional: float = 5.0
    sandbox: bool = False

    @classmethod
    def from_env(cls, prefix: str = "MEXC") -> "BotConfig":
        """Create a configuration object from environment variables.

        The following variables are recognised (defaults shown in brackets):

        - ``{prefix}_API_KEY`` (required)
        - ``{prefix}_API_SECRET`` (required)
        - ``{prefix}_SYMBOL`` (BTCUSDT)
        - ``{prefix}_INVESTMENT_EUR`` (100.0)
        - ``{prefix}_FAST_WINDOW`` (5)
        - ``{prefix}_SLOW_WINDOW`` (20)
        - ``{prefix}_KLINE_INTERVAL`` (1m)
        - ``{prefix}_RECV_WINDOW`` (5000)
        - ``{prefix}_BASE_URL`` (https://api.mexc.com)
        - ``{prefix}_SANDBOX`` (False)
        - ``{prefix}_EUR_USDT_SYMBOL`` (EURUSDT)
        - ``{prefix}_MIN_NOTIONAL`` (5.0)
        """.format(prefix=prefix)

        api_key = _require_env(f"{prefix}_API_KEY")
        api_secret = _require_env(f"{prefix}_API_SECRET")

        return cls(
            api_key=api_key,
            api_secret=api_secret,
            symbol=os.getenv(f"{prefix}_SYMBOL", "BTCUSDT"),
            investment_eur=float(os.getenv(f"{prefix}_INVESTMENT_EUR", "100")),
            fast_window=int(os.getenv(f"{prefix}_FAST_WINDOW", "5")),
            slow_window=int(os.getenv(f"{prefix}_SLOW_WINDOW", "20")),
            kline_interval=os.getenv(f"{prefix}_KLINE_INTERVAL", "1m"),
            recv_window=int(os.getenv(f"{prefix}_RECV_WINDOW", "5000")),
            base_url=os.getenv(f"{prefix}_BASE_URL", "https://api.mexc.com"),
            sandbox=_str_to_bool(os.getenv(f"{prefix}_SANDBOX", "false")),
            eur_usdt_symbol=os.getenv(f"{prefix}_EUR_USDT_SYMBOL", "EURUSDT"),
            min_notional=float(os.getenv(f"{prefix}_MIN_NOTIONAL", "5")),
        )


def _require_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise EnvironmentError(f"Environment variable {name} is required")
    return value


def _str_to_bool(value: Optional[str]) -> bool:
    if value is None:
        return False
    return value.strip().lower() in {"1", "true", "yes", "y"}
