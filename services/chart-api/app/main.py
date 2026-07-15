from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import charts, health, locations
from app.core.config import settings
from app.core.errors import ApiError, api_error_handler
from app.core.logging import configure_logging
from app.services.calculator_adapter import CalculatorAdapter
from app.services.location_catalog import LocationCatalog


def create_app() -> FastAPI:
    configure_logging()
    app = FastAPI(title="Vedic Chart API", version=settings.version)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_exception_handler(ApiError, api_error_handler)
    app.state.location_catalog = LocationCatalog(settings.location_catalog_path)
    app.state.calculator = CalculatorAdapter(settings.calculator_scripts_dir, settings.calculator_commit)
    app.include_router(health.router, prefix="/api/v1", tags=["health"])
    app.include_router(locations.router, prefix="/api/v1", tags=["locations"])
    app.include_router(charts.router, prefix="/api/v1", tags=["charts"])
    return app


app = create_app()
