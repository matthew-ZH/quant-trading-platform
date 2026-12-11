from fastapi import FastAPI

from .api.routes import health, market, strategies
from .config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.include_router(health.router)
    app.include_router(market.router, prefix="/api/v1")
    app.include_router(strategies.router, prefix="/api/v1")
    return app


app = create_app()
