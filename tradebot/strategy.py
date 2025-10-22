from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional


@dataclass
class MovingAverageStrategy:
    """Simple moving-average cross-over strategy."""

    fast_window: int = 5
    slow_window: int = 20

    def _moving_average(self, series: Iterable[float], window: int) -> float:
        values = list(series)
        if len(values) < window:
            raise ValueError("Not enough data for moving average")
        return sum(values[-window:]) / window

    def generate_signal(self, closes: Iterable[float]) -> Optional[str]:
        closes = list(closes)
        required_points = max(self.fast_window, self.slow_window) + 1
        if len(closes) < required_points:
            return None

        fast_now = self._moving_average(closes, self.fast_window)
        slow_now = self._moving_average(closes, self.slow_window)

        fast_prev = self._moving_average(closes[:-1], self.fast_window)
        slow_prev = self._moving_average(closes[:-1], self.slow_window)

        if fast_prev <= slow_prev and fast_now > slow_now:
            return "BUY"
        if fast_prev >= slow_prev and fast_now < slow_now:
            return "SELL"
        return None
