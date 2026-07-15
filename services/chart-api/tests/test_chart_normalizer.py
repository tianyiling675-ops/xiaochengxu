from datetime import date

from app.schemas.chart_request import BirthInfo
from app.schemas.location import LocationInfo
from app.services.chart_normalizer import normalize_chart


def raw_point(sign, sign_idx, longitude, degree, house=1, retrograde=False):
    return {
        "sign": sign,
        "sign_idx": sign_idx,
        "longitude": longitude,
        "degree": degree,
        "deg_str": "10°00'",
        "house": house,
        "retrograde": retrograde,
        "nakshatra": {"name": "Ashwini", "pada": 1, "lord": "Ketu"},
    }


def test_normalize_chart_maps_basic_fields():
    chart = {
        "ayanamsa": 23.9,
        "lagna": raw_point("Aries", 0, 10, 10),
        "planets": {
            "Sun": raw_point("Aries", 0, 10, 10, 1),
            "Moon": raw_point("Taurus", 1, 40, 10, 2),
            "Mars": raw_point("Gemini", 2, 70, 10, 3),
            "Mercury": raw_point("Cancer", 3, 100, 10, 4),
            "Jupiter": raw_point("Leo", 4, 130, 10, 5),
            "Venus": raw_point("Virgo", 5, 160, 10, 6),
            "Saturn": raw_point("Libra", 6, 190, 10, 7),
            "Rahu": raw_point("Scorpio", 7, 220, 10, 8, True),
            "Ketu": raw_point("Taurus", 1, 40, 10, 2, True),
        },
        "dashas": [
            {
                "planet": "Jupiter",
                "start": "2020-01",
                "end": "2036-01",
                "is_current": True,
                "antardashas": [
                    {"planet": "Saturn", "start": "2025-01", "end": "2027-01", "is_current": True}
                ],
            }
        ],
        "sav": {},
    }
    transit = {"date": "2026-07-10", "planets": {"Saturn": {"sign": "Pisces", "house": 12}}}
    birth = BirthInfo(date=date(1995, 6, 18), time="14:35")
    location = LocationInfo(
        provinceName="北京市",
        cityName="北京市",
        cityAdcode="110000",
        anchorId="110000_center",
        anchorLabel="中心城区",
        displayLabel="中心城区（39.9042, 116.4074）",
        latitude=39.9042,
        longitude=116.4074,
        timezoneId="Asia/Shanghai",
        precisionLevel="city_anchor",
        coordinateSource="manual_anchor",
    )
    result = normalize_chart("chart_test", birth, location, chart, transit)
    assert result.chartId == "chart_test"
    assert result.lagna.sign == "Aries"
    assert len(result.planets) == 9
    assert result.houses[0].occupants == ["Sun"]
    assert result.dashas.currentMahadasha.lord == "Jupiter"
    assert result.transits.planets[0].id == "Saturn"
