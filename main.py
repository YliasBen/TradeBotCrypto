from __future__ import annotations

import argparse
import logging
import sys
import time

from tradebot import BotConfig, MexcClient, MovingAverageStrategy, Trader


def configure_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        stream=sys.stdout,
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Automated Bitcoin trade bot for MEXC")
    parser.add_argument("--once", action="store_true", help="Run a single evaluation cycle")
    parser.add_argument("--interval", type=int, default=60, help="Loop interval in seconds")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")
    parser.add_argument(
        "--env-prefix",
        default="MEXC",
        help="Environment variable prefix for configuration (default: MEXC)",
    )
    return parser.parse_args()


def build_trader(args: argparse.Namespace) -> Trader:
    config = BotConfig.from_env(prefix=args.env_prefix)
    client = MexcClient(
        api_key=config.api_key,
        api_secret=config.api_secret,
        base_url=config.base_url,
        recv_window=config.recv_window,
    )
    strategy = MovingAverageStrategy(
        fast_window=config.fast_window, slow_window=config.slow_window
    )
    trader = Trader(config=config, client=client, strategy=strategy)
    trader.sync_balances()
    return trader


def main() -> None:
    args = parse_args()
    configure_logging(args.verbose)
    trader = build_trader(args)
    if args.once:
        trader.evaluate()
        return
    while True:
        trader.evaluate()
        time.sleep(args.interval)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user")
