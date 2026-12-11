import pandas as pd

from ...analytics.indicators import sma

NAME = "sma-cross"
DESCRIPTION = "Long when the fast SMA is above the slow SMA, flat otherwise."


def generate_signal(bars: pd.DataFrame, fast: int = 10, slow: int = 30) -> pd.Series:
    if fast >= slow:
        raise ValueError("fast must be smaller than slow")
    close = bars["close"]
    return (sma(close, fast) > sma(close, slow)).astype(int)
