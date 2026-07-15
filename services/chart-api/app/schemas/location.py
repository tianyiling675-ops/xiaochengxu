from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class LocationInfo(BaseModel):
    provinceName: str
    cityName: str
    cityAdcode: str
    anchorId: str
    anchorLabel: str
    displayLabel: str = ""
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    timezoneId: str
    precisionLevel: Literal["city_center", "city_anchor"]
    coordinateSource: Literal["amap_district_center", "manual_anchor"]
