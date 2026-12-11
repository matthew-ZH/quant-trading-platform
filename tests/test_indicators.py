import pandas as pd

from quant.analytics.indicators import ema, max_drawdown, rsi, sharpe_ratio, sma


def test_sma_last_value_is_window_mean():
    series = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    assert sma(series, 3).iloc[-1] == 4.0
    assert sma(series, 3).isna().sum() == 2


def test_ema_tracks_constant_series():
    series = pd.Series([7.0] * 10)
    assert (ema(series, span=3) == 7.0).all()


def test_rsi_on_monotonic_rise_is_100():
    series = pd.Series(range(1, 30), dtype=float)
    assert rsi(series, period=14).iloc[-1] == 100.0


def test_sharpe_of_constant_returns_is_zero():
    returns = pd.Series([0.0] * 20)
    assert sharpe_ratio(returns) == 0.0


def test_max_drawdown():
    equity = pd.Series([100.0, 120.0, 90.0, 110.0])
    assert max_drawdown(equity) == 90.0 / 120.0 - 1.0
