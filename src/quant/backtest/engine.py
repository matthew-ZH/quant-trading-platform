from dataclasses import dataclass

import pandas as pd

from ..analytics.indicators import annualized_return, max_drawdown, sharpe_ratio


@dataclass(frozen=True)
class BacktestResult:
    equity: pd.Series
    returns: pd.Series
    total_return: float
    annualized_return: float
    sharpe: float
    max_drawdown: float
    turnover: int


def run(
    bars: pd.DataFrame,
    signal: pd.Series,
    initial_cash: float = 100_000.0,
    commission: float = 0.0005,
) -> BacktestResult:
    """Long/flat backtest. Signals are executed on the following bar."""
    if bars.empty:
        raise ValueError("no bars in requested range")

    position = signal.shift(1).fillna(0).astype(int)
    asset_returns = bars["close"].pct_change().fillna(0.0)
    trades = position.diff().abs()
    trades.iloc[0] = position.iloc[0]

    strategy_returns = position * asset_returns - trades * commission
    equity = (1.0 + strategy_returns).cumprod() * initial_cash
    total_return = float(equity.iloc[-1] / initial_cash - 1.0)

    return BacktestResult(
        equity=equity,
        returns=strategy_returns,
        total_return=total_return,
        annualized_return=annualized_return(strategy_returns),
        sharpe=sharpe_ratio(strategy_returns),
        max_drawdown=max_drawdown(equity),
        turnover=int(trades.sum()),
    )
