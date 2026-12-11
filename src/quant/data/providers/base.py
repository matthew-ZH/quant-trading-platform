import zlib
from datetime import date
from typing import Protocol

import numpy as np
import pandas as pd


class MarketDataProvider(Protocol):
    """OHLCV source. Implementations must return bars indexed by trading date."""

    def get_bars(self, symbol: str, start: date, end: date) -> pd.DataFrame: ...


class SyntheticProvider:
    """Deterministic random-walk OHLCV generator for local development and tests."""

    def get_bars(self, symbol: str, start: date, end: date) -> pd.DataFrame:
        days = pd.bdate_range(start, end)
        if days.empty:
            return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])

        seed = zlib.crc32(symbol.encode("utf-8"))
        rng = np.random.default_rng(seed)
        returns = rng.normal(0.0004, 0.012, len(days))
        close = 100.0 * np.exp(np.cumsum(returns))
        open_ = np.concatenate([[close[0]], close[:-1]])
        high = np.maximum(open_, close) * (1.0 + rng.uniform(0.0, 0.004, len(days)))
        low = np.minimum(open_, close) * (1.0 - rng.uniform(0.0, 0.004, len(days)))
        volume = rng.integers(1_000_000, 5_000_000, len(days))

        return pd.DataFrame(
            {"open": open_, "high": high, "low": low, "close": close, "volume": volume},
            index=days,
        )
