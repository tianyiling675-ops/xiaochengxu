from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CITY_FILE = ROOT / "data" / "city_catalog.generated.json"
OVERRIDES_FILE = ROOT / "data" / "city_anchor_overrides.json"
OUT_FILE = ROOT / "data" / "location_catalog.json"


def display_label(label: str, lat: float, lon: float) -> str:
    return f"{label}（{lat:.4f}, {lon:.4f}）"


def center_anchor(city: dict) -> dict:
    lat = float(city["latitude"])
    lon = float(city["longitude"])
    return {
        "anchorId": f"{city['cityAdcode']}_center",
        "label": "中心城区",
        "displayLabel": display_label("中心城区", lat, lon),
        "latitude": lat,
        "longitude": lon,
        "precisionLevel": "city_center",
        "coordinateSource": "amap_district_center",
    }


def normalize_anchor(anchor: dict) -> dict:
    lat = float(anchor["latitude"])
    lon = float(anchor["longitude"])
    label = anchor["label"]
    return {
        **anchor,
        "displayLabel": display_label(label, lat, lon),
        "latitude": lat,
        "longitude": lon,
    }


def main() -> None:
    city_data = json.loads(CITY_FILE.read_text(encoding="utf-8"))
    cities = city_data["items"]
    overrides = json.loads(OVERRIDES_FILE.read_text(encoding="utf-8")).get("items", {})
    items = []
    for city in cities:
        override = overrides.get(city["cityAdcode"])
        anchors = [normalize_anchor(a) for a in override["anchors"]] if override else [center_anchor(city)]
        items.append(
            {
                "provinceName": city["provinceName"],
                "provinceAdcode": city["provinceAdcode"],
                "cityName": city["cityName"],
                "cityAdcode": city["cityAdcode"],
                "timezoneId": city["timezoneId"],
                "anchors": anchors,
            }
        )
    catalog = {
        "version": catalog_version(city_data),
        "supportedRegions": ["CN_MAINLAND", "HK", "MO"],
        "unsupportedRegions": ["TW", "OVERSEAS"],
        "coordinateOrder": "latitude,longitude",
        "items": items,
    }
    OUT_FILE.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {OUT_FILE} ({len(items)} cities)")


def catalog_version(city_data: dict) -> str:
    generated_at = city_data.get("generatedAt")
    if isinstance(generated_at, str) and len(generated_at) >= 10:
        try:
            return datetime.fromisoformat(generated_at[:10]).date().isoformat()
        except ValueError:
            pass
    return datetime.now().date().isoformat()


if __name__ == "__main__":
    main()
