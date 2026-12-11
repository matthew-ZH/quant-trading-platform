from datetime import date, timedelta

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ...backtest.engine import run
from ...backtest.strategies import STRATEGIES, STRATEGY_META
from ...data.providers.base import SyntheticProvider

router = APIRouter(tags=["strategies"])
_provider = SyntheticProvider()


class BacktestRequest(BaseModel):
    symbol: str = Field(default="AAPL", min_length=1)
    start: date | None = None
    end: date | None = None
    fast: int = Field(default=10, ge=2)
    slow: int = Field(default=30, ge=3)
    initial_cash: float = Field(default=100_000.0, gt=0)


@router.get("/strategies")
def list_strategies() -> list[dict]:
    return [
        {"name": name, "description": meta["description"], "params": meta["params"]}
        for name, meta in STRATEGY_META.items()
    ]


@router.post("/strategies/sma-cross/backtest")
def backtest_sma_cross(request: BacktestRequest) -> dict:
    end = request.end or date.today()
    start = request.start or end - timedelta(days=365)
    if start >= end:
        raise HTTPException(status_code=400, detail="start must be before end")

    try:
        bars = _provider.get_bars(request.symbol.upper(), start, end)
        signal = STRATEGIES["sma-cross"](bars, fast=request.fast, slow=request.slow)
        result = run(bars, signal, initial_cash=request.initial_cash)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    equity_curve = [
        {"date": timestamp.strftime("%Y-%m-%d"), "equity": round(float(value), 2)}
        for timestamp, value in result.equity.items()
    ]

    return {
        "symbol": request.symbol.upper(),
        "strategy": "sma-cross",
        "params": {"fast": request.fast, "slow": request.slow},
        "metrics": {
            "total_return": result.total_return,
            "annualized_return": result.annualized_return,
            "sharpe": result.sharpe,
            "max_drawdown": result.max_drawdown,
            "turnover": result.turnover,
        },
        "equity_curve": equity_curve,
    }
