from __future__ import annotations

import json
from pathlib import Path

from app.core.errors import ApiError
from app.schemas.location import LocationInfo


class LocationCatalog:
    def __init__(self, path: Path):
        self.path = path
        self._data: dict | None = None

    def load(self) -> dict:
        if self._data is None:
            if not self.path.exists():
                raise ApiError("calculator_unavailable", "地点目录不可用。", status_code=503)
            self._data = json.loads(self.path.read_text(encoding="utf-8"))
        return self._data

    def status(self) -> dict:
        data = self.load()
        items = data.get("items", [])
        return {
            "available": True,
            "version": data.get("version"),
            "cityCount": len(items),
            "anchorCityCount": sum(1 for item in items if len(item.get("anchors", [])) > 1),
        }

    def raw(self) -> dict:
        return self.load()

    def resolve(self, city_adcode: str, anchor_id: str) -> LocationInfo:
        for city in self.load().get("items", []):
            if city.get("cityAdcode") != city_adcode:
                continue
            for anchor in city.get("anchors", []):
                if anchor.get("anchorId") == anchor_id:
                    return LocationInfo(
                        provinceName=city["provinceName"],
                        cityName=city["cityName"],
                        cityAdcode=city["cityAdcode"],
                        anchorId=anchor["anchorId"],
                        anchorLabel=anchor["label"],
                        displayLabel=anchor["displayLabel"],
                        latitude=anchor["latitude"],
                        longitude=anchor["longitude"],
                        timezoneId=city["timezoneId"],
                        precisionLevel=anchor["precisionLevel"],
                        coordinateSource=anchor["coordinateSource"],
                    )
        raise ApiError("unknown_location_anchor", "出生地点范围不在当前地点目录中。", status_code=400)
