import numpy as np
import pandas as pd

TRADING_DAYS = 252


def sma(series: pd.Series, window: int) -> pd.Series:
    return series.rolling(window).mean()


def ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()


def rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    avg_gain = delta.clip(lower=0).ewm(alpha=1.0 / period, adjust=False).mean()
    avg_loss = (-delta.clip(upper=0)).ewm(alpha=1.0 / period, adjust=False).mean()
    rs = avg_gain / avg_loss
    return 100.0 - 100.0 / (1.0 + rs)


def daily_returns(series: pd.Series) -> pd.Series:
    return series.pct_change().fillna(0.0)


def annualized_return(returns: pd.Series, periods: int = TRADING_DAYS) -> float:
    if returns.empty:
        return 0.0
    total = float((1.0 + returns).prod())
    return float(total ** (periods / len(returns)) - 1.0)


def sharpe_ratio(returns: pd.Series, periods: int = TRADING_DAYS) -> float:
    std = returns.std()
    if returns.empty or pd.isna(std) or std == 0.0:
        return 0.0
    return float(returns.mean() / std * np.sqrt(periods))


def max_drawdown(equity: pd.Series) -> float:
    if equity.empty:
        return 0.0
    peak = equity.cummax()
    return float((equity / peak - 1.0).min())
