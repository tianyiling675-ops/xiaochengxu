from __future__ import annotations

import json
import sys
from pathlib import Path


def fail(message: str) -> None:
    raise SystemExit(message)


def expected_label(anchor: dict) -> str:
    return f"{anchor['label']}（{float(anchor['latitude']):.4f}, {float(anchor['longitude']):.4f}）"


def main(path: str) -> None:
    catalog = json.loads(Path(path).read_text(encoding="utf-8"))
    if catalog.get("coordinateOrder") != "latitude,longitude":
        fail("coordinateOrder must be latitude,longitude")
    for city in catalog.get("items", []):
        if not city.get("cityAdcode"):
            fail("missing cityAdcode")
        if not city.get("timezoneId"):
            fail(f"missing timezoneId: {city.get('cityName')}")
        name_text = city.get("provinceName", "") + city.get("cityName", "")
        if "台湾" in name_text:
            fail("Taiwan must not be present")
        anchors = city.get("anchors") or []
        if not anchors:
            fail(f"missing anchors: {city.get('cityName')}")
        for anchor in anchors:
            if not anchor.get("anchorId"):
                fail(f"missing anchorId: {city.get('cityName')}")
            lat = float(anchor["latitude"])
            lon = float(anchor["longitude"])
            if not -90 <= lat <= 90:
                fail(f"invalid latitude: {anchor}")
            if not -180 <= lon <= 180:
                fail(f"invalid longitude: {anchor}")
            if city["timezoneId"] == "Asia/Shanghai" and not (15 <= lat <= 54 and 73 <= lon <= 135):
                fail(f"mainland coordinate out of rough bounds: {city.get('cityName')} {anchor}")
            if anchor.get("displayLabel") != expected_label(anchor):
                fail(f"displayLabel mismatch: {anchor}")
    print(f"ok: {len(catalog.get('items', []))} cities")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        fail("usage: python tools/validate_location_catalog.py data/location_catalog.json")
    main(sys.argv[1])
