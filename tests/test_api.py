from fastapi.testclient import TestClient

from quant.main import app

client = TestClient(app)


def test_healthz():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_bars_are_deterministic_per_symbol():
    params = {"start": "2025-01-01", "end": "2025-03-01"}
    first = client.get("/api/v1/market/AAPL/bars", params=params).json()
    second = client.get("/api/v1/market/AAPL/bars", params=params).json()

    assert first
    assert first == second
    assert {"date", "open", "high", "low", "close", "volume"} <= set(first[0])


def test_strategies_listing():
    names = [item["name"] for item in client.get("/api/v1/strategies").json()]
    assert "sma-cross" in names


def test_backtest_endpoint():
    payload = {"symbol": "AAPL", "start": "2024-01-01", "end": "2025-01-01"}
    response = client.post("/api/v1/strategies/sma-cross/backtest", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert body["strategy"] == "sma-cross"
    assert set(body["metrics"]) == {
        "total_return",
        "annualized_return",
        "sharpe",
        "max_drawdown",
        "turnover",
    }
    assert len(body["equity_curve"]) > 200


def test_backtest_rejects_inverted_window():
    payload = {"symbol": "AAPL", "start": "2025-02-01", "end": "2025-01-01"}
    response = client.post("/api/v1/strategies/sma-cross/backtest", json=payload)
    assert response.status_code == 400
