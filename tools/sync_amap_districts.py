from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "city_catalog.generated.json"
API = "https://restapi.amap.com/v3/config/district"


def parse_center(center: str) -> tuple[float, float]:
    if not center:
        raise ValueError("empty center")
    lng, lat = center.split(",", 1)
    return float(lat), float(lng)


def timezone_for(adcode: str) -> str:
    if adcode.startswith("81"):
        return "Asia/Hong_Kong"
    if adcode.startswith("82"):
        return "Asia/Macau"
    return "Asia/Shanghai"


def flatten_city_items(districts: list[dict]) -> list[dict]:
    items: list[dict] = []
    seen: set[str] = set()
    for province in districts:
        province_name = province.get("name", "")
        province_adcode = str(province.get("adcode", ""))
        if province_adcode.startswith("71") or "台湾" in province_name:
            continue

        children = province.get("districts") or []
        city_like = children if children else [province]
        for city in city_like:
            city_name = city.get("name") or province_name
            city_adcode = str(city.get("adcode") or province_adcode)
            if city_adcode in seen or city_adcode.startswith("71") or "台湾" in city_name:
                continue
            center = city.get("center") or province.get("center")
            try:
                lat, lng = parse_center(center)
            except Exception:
                continue
            seen.add(city_adcode)
            items.append(
                {
                    "provinceName": province_name,
                    "provinceAdcode": province_adcode,
                    "cityName": city_name,
                    "cityAdcode": city_adcode,
                    "latitude": round(lat, 6),
                    "longitude": round(lng, 6),
                    "timezoneId": timezone_for(city_adcode),
                    "coordinateSource": "amap_district_center",
                    "precisionLevel": "city_center",
                }
            )
    return sorted(items, key=lambda item: item["cityAdcode"])


def main() -> None:
    key = os.environ.get("AMAP_KEY")
    if not key:
        raise SystemExit("AMAP_KEY is required")
    params = urlencode(
        {
            "keywords": "中国",
            "subdistrict": 2,
            "extensions": "base",
            "output": "JSON",
            "key": key,
        }
    )
    with urlopen(f"{API}?{params}", timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if payload.get("status") != "1":
        raise SystemExit(f"AMap error: {payload}")
    districts = payload.get("districts", [])
    if len(districts) == 1 and districts[0].get("districts"):
        districts = districts[0]["districts"]
    data = {
        "generatedAt": datetime.now(timezone.utc).astimezone().isoformat(),
        "source": "amap_district_api",
        "coordinateOrderFromSource": "longitude,latitude",
        "displayCoordinateOrder": "latitude,longitude",
        "items": flatten_city_items(districts),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {OUT} ({len(data['items'])} cities)")


if __name__ == "__main__":
    main()
