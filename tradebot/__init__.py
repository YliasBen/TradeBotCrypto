"""TradeBot package exposing convenient helpers."""

from .config import BotConfig
from .mexc_client import MexcClient
from .strategy import MovingAverageStrategy
from .trader import Trader

__all__ = [
    "BotConfig",
    "MexcClient",
    "MovingAverageStrategy",
    "Trader",
]
