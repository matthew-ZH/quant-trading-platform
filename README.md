# quant

Quantitative analysis platform skeleton: market data access, technical indicators,
a minimal vectorized backtester, and an HTTP API.

## Quickstart

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
uvicorn quant.main:app --reload
```

Open http://127.0.0.1:8000/docs for the interactive API docs.

```bash
pytest
```

## API

| Method | Path | Description |
|---|---|---|
| GET | `/healthz` | Liveness probe |
| GET | `/api/v1/market/{symbol}/bars` | OHLCV bars (`start`/`end` as `YYYY-MM-DD`) |
| GET | `/api/v1/strategies` | List available strategies and parameters |
| POST | `/api/v1/strategies/sma-cross/backtest` | Run an SMA-cross backtest, returns metrics + equity curve |

## Layout

```
src/quant/
  main.py                 FastAPI app factory
  config.py               pydantic-settings based configuration
  api/routes/             HTTP route modules
  data/providers/         MarketDataProvider protocol + synthetic provider
  analytics/indicators.py SMA, EMA, RSI, returns, Sharpe, max drawdown
  backtest/engine.py      Vectorized long/flat backtester with commission
  backtest/strategies/    Strategy signal generators
tests/                    pytest suite
```

## Design notes

- Market data is behind the `MarketDataProvider` protocol; the shipped
  `SyntheticProvider` is deterministic per symbol so tests and demos are
  reproducible. Swap in a real vendor/provider without touching API or
  backtest code.
- Backtest fills are executed on the next bar (`signal.shift(1)`) to avoid
  look-ahead bias; commission is charged on position changes.
- Configuration comes from environment variables with the `QUANT_` prefix
  (see `.env.example`).

## Roadmap

- Real market data adapters (equities, crypto) with caching and rate limits
- Persistence layer for instruments, bars, and backtest runs
- Portfolio construction and risk analytics (VaR, exposure, attribution)
- Paper/live execution adapter interface
- Scheduled data ingestion jobs
