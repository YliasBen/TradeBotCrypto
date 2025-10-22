from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import List

from .config import BotConfig
from .mexc_client import MexcClient
from .strategy import MovingAverageStrategy

_LOGGER = logging.getLogger(__name__)


@dataclass
class TradeContext:
    last_signal: str | None = None
    position_size: float = 0.0
    quote_balance: float = 0.0


@dataclass
class Trader:
    config: BotConfig
    client: MexcClient
    strategy: MovingAverageStrategy
    context: TradeContext = field(default_factory=TradeContext)

    def _extract_closes(self, klines: List[List[float]]) -> List[float]:
        closes = [float(kline[4]) for kline in klines]
        return closes

    def _convert_eur_to_usdt(self) -> float:
        price = self.client.get_price(self.config.eur_usdt_symbol)
        usdt_amount = self.config.investment_eur * price
        _LOGGER.info(
            "Converted %.2f EUR to %.2f USDT using %s price %.4f",
            self.config.investment_eur,
            usdt_amount,
            self.config.eur_usdt_symbol,
            price,
        )
        return usdt_amount

    def sync_balances(self) -> None:
        account = self.client.get_account_info()
        balances = {item["asset"]: float(item["free"]) for item in account.get("balances", [])}
        base_asset = self.config.symbol.replace("USDT", "")
        self.context.position_size = balances.get(base_asset, 0.0)
        self.context.quote_balance = balances.get("USDT", 0.0)
        _LOGGER.info(
            "Account balances: %s %.8f, USDT %.2f",
            base_asset,
            self.context.position_size,
            self.context.quote_balance,
        )

    def evaluate(self) -> None:
        self.sync_balances()
        klines = self.client.get_klines(
            self.config.symbol, self.config.kline_interval, self.config.slow_window * 3
        )
        closes = self._extract_closes(klines)
        signal = self.strategy.generate_signal(closes)
        _LOGGER.info("Strategy signal: %s", signal)
        if signal and signal != self.context.last_signal:
            if signal == "BUY":
                self._handle_buy()
            elif signal == "SELL":
                self._handle_sell()
            self.context.last_signal = signal

    def _handle_buy(self) -> None:
        desired_amount = self._convert_eur_to_usdt()
        available_quote = self.context.quote_balance
        if available_quote <= 0:
            _LOGGER.warning("Skipping BUY: insufficient USDT balance (%.2f)", available_quote)
            return
        quote_amount = min(available_quote, desired_amount)
        if quote_amount < self.config.min_notional:
            _LOGGER.warning(
                "Skipping BUY: required %.2f USDT is below minimum notional of %.2f",
                quote_amount,
                self.config.min_notional,
            )
            return
        _LOGGER.info(
            "Submitting BUY market order for %s worth %.2f USDT",
            self.config.symbol,
            quote_amount,
        )
        response = self.client.create_market_order(
            symbol=self.config.symbol,
            side="BUY",
            quote_quantity=quote_amount,
        )
        _LOGGER.info("Buy order response: %s", response)
        self.sync_balances()

    def _handle_sell(self) -> None:
        if self.context.position_size <= 0:
            _LOGGER.info("No position to sell")
            return
        _LOGGER.info(
            "Submitting SELL market order for %.8f %s",
            self.context.position_size,
            self.config.symbol.replace("USDT", ""),
        )
        response = self.client.create_market_order(
            symbol=self.config.symbol,
            side="SELL",
            base_quantity=self.context.position_size,
        )
        _LOGGER.info("Sell order response: %s", response)
        self.sync_balances()
