from __future__ import annotations

from fastapi import APIRouter, Request


router = APIRouter()


@router.get("/locations/catalog")
def location_catalog(request: Request) -> dict:
    return request.app.state.location_catalog.raw()
