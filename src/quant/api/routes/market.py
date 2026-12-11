import json
from datetime import date, timedelta

from fastapi import APIRouter, HTTPException, Query

from ...data.providers.base import SyntheticProvider

router = APIRouter(tags=["market"])
_provider = SyntheticProvider()


@router.get("/market/{symbol}/bars")
def get_bars(
    symbol: str,
    start: date | None = Query(default=None, description="Inclusive start date"),
    end: date | None = Query(default=None, description="Inclusive end date"),
) -> list[dict]:
    end = end or date.today()
    start = start or end - timedelta(days=365)
    if start >= end:
        raise HTTPException(status_code=400, detail="start must be before end")

    bars = _provider.get_bars(symbol.upper(), start, end)
    bars = bars.reset_index(names="date")
    bars["date"] = bars["date"].dt.strftime("%Y-%m-%d")
    return json.loads(bars.to_json(orient="records"))
