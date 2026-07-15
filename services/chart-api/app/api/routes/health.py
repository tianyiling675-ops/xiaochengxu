from __future__ import annotations

from fastapi import APIRouter, Request

from app.core.config import settings


router = APIRouter()


@router.get("/health")
def health(request: Request) -> dict:
    adapter = request.app.state.calculator
    catalog = request.app.state.location_catalog
    calc_status = adapter.status()
    return {
        "ok": True,
        "version": settings.version,
        "calculator": calc_status.__dict__,
        "locationCatalog": catalog.status(),
    }
