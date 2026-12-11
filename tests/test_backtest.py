import pandas as pd
import pytest

from quant.backtest.engine import run
from quant.backtest.strategies.sma_cross import generate_signal


def make_bars(closes: list[float]) -> pd.DataFrame:
    index = pd.bdate_range("2025-01-01", periods=len(closes))
    return pd.DataFrame({"close": closes}, index=index)


def test_long_position_captures_uptrend():
    bars = make_bars([100.0 + i for i in range(30)])
    signal = pd.Series(1, index=bars.index)

    result = run(bars, signal, initial_cash=10_000.0, commission=0.0)

    assert result.total_return > 0
    assert result.equity.iloc[-1] > 10_000.0
    assert result.max_drawdown == 0.0


def test_signal_is_applied_on_next_bar():
    bars = make_bars([100.0, 200.0, 200.0])
    signal = pd.Series([1, 0, 0], index=bars.index)

    result = run(bars, signal, initial_cash=1_000.0, commission=0.0)

    assert result.total_return == pytest.approx(1.0)


def test_empty_bars_raise():
    with pytest.raises(ValueError):
        run(make_bars([]), pd.Series(dtype=int))


def test_sma_cross_rejects_inverted_windows():
    with pytest.raises(ValueError):
        generate_signal(make_bars([1.0] * 40), fast=30, slow=10)
