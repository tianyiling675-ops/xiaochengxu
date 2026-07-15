from __future__ import annotations

from datetime import datetime

from app.core.config import settings
from app.schemas.chart_request import BirthInfo
from app.schemas.chart_response import (
    BirthResult,
    CalculationSettings,
    ChartPoint,
    ChartResult,
    DashaPeriod,
    DashaSummary,
    HouseInfo,
    NakshatraInfo,
    TransitPoint,
    TransitSummary,
)
from app.schemas.location import LocationInfo
from app.services.chart_validator import REQUIRED_PLANETS, validate_raw_chart


SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
SIGN_ZH = {
    "Aries": "白羊座",
    "Taurus": "金牛座",
    "Gemini": "双子座",
    "Cancer": "巨蟹座",
    "Leo": "狮子座",
    "Virgo": "处女座",
    "Libra": "天秤座",
    "Scorpio": "天蝎座",
    "Sagittarius": "射手座",
    "Capricorn": "摩羯座",
    "Aquarius": "水瓶座",
    "Pisces": "双鱼座",
}
PLANET_ZH = {
    "Lagna": "上升",
    "Sun": "太阳",
    "Moon": "月亮",
    "Mars": "火星",
    "Mercury": "水星",
    "Jupiter": "木星",
    "Venus": "金星",
    "Saturn": "土星",
    "Rahu": "罗睺",
    "Ketu": "计都",
}


def _point(name: str, raw: dict) -> ChartPoint:
    nak = raw.get("nakshatra")
    return ChartPoint(
        id=name,
        nameZh=PLANET_ZH.get(name, name),
        nameEn=name,
        sign=raw["sign"],
        signZh=SIGN_ZH.get(raw["sign"]),
        signIndex=int(raw["sign_idx"]),
        longitude=float(raw["longitude"]),
        degreeInSign=float(raw["degree"]),
        degreeText=raw.get("deg_str", ""),
        house=raw.get("house"),
        retrograde=raw.get("retrograde"),
        nakshatra=NakshatraInfo(**nak) if nak else None,
    )


def _houses(chart: dict) -> list[HouseInfo]:
    lagna_idx = int(chart["lagna"]["sign_idx"])
    occupants_by_house: dict[int, list[str]] = {}
    for name, planet in chart.get("planets", {}).items():
        house = planet.get("house")
        if house:
            occupants_by_house.setdefault(int(house), []).append(name)
    return [
        HouseInfo(
            house=house,
            sign=SIGNS[(lagna_idx + house - 1) % 12],
            signZh=SIGN_ZH.get(SIGNS[(lagna_idx + house - 1) % 12]),
            signIndex=(lagna_idx + house - 1) % 12,
            occupants=occupants_by_house.get(house, []),
        )
        for house in range(1, 13)
    ]


def _dashas(chart: dict) -> DashaSummary | None:
    current_maha = None
    current_antar = None
    for period in chart.get("dashas", []) or []:
        if period.get("is_current"):
            current_maha = DashaPeriod(lord=period["planet"], start=period["start"], end=period["end"])
            for antar in period.get("antardashas", []) or []:
                if antar.get("is_current"):
                    current_antar = DashaPeriod(lord=antar["planet"], start=antar["start"], end=antar["end"])
                    break
            break
    if not current_maha and not current_antar:
        return None
    return DashaSummary(currentMahadasha=current_maha, currentAntardasha=current_antar)


def _transits(raw_transit: dict, warnings: list[str]) -> TransitSummary | None:
    if not raw_transit:
        warnings.append("transit data missing")
        return None
    points = []
    for name in ["Saturn", "Jupiter", "Rahu", "Ketu", "Sun", "Moon", "Mars", "Mercury", "Venus"]:
        raw = (raw_transit.get("planets") or {}).get(name)
        if not raw:
            warnings.append(f"transit planet missing: {name}")
            continue
        points.append(
            TransitPoint(
                id=name,
                nameZh=PLANET_ZH.get(name, name),
                sign=raw["sign"],
                signZh=SIGN_ZH.get(raw["sign"]),
                longitude=raw.get("longitude"),
                degreeText=raw.get("deg_str") or raw.get("degreeText"),
                houseFromLagna=raw.get("house"),
                houseFromMoon=raw.get("house_from_moon"),
                retrograde=raw.get("retrograde"),
            )
        )
    return TransitSummary(calculatedAt=raw_transit.get("date", datetime.now().strftime("%Y-%m-%d")), planets=points)


def normalize_chart(chart_id: str, birth: BirthInfo, location: LocationInfo, raw_chart: dict, raw_transit: dict) -> ChartResult:
    warnings: list[str] = []
    missing = [name for name in REQUIRED_PLANETS if name not in raw_chart.get("planets", {})]
    if missing:
        warnings.append("missing planets: " + ", ".join(missing))
    validations = validate_raw_chart(raw_chart)
    lagna = _point("Lagna", raw_chart["lagna"]) if raw_chart.get("lagna") else None
    planets = [_point(name, raw_chart["planets"][name]) for name in REQUIRED_PLANETS if name in raw_chart.get("planets", {})]
    ayanamsa_value = raw_chart.get("ayanamsa")
    ayanamsa = "TRUE_CITRA"
    if ayanamsa_value is not None:
        ayanamsa = f"TRUE_CITRA ({float(ayanamsa_value):.4f}°)"
    return ChartResult(
        chartId=chart_id,
        birth=BirthResult(inputDate=birth.date.isoformat(), inputTime=birth.time, timeAccuracy=birth.timeAccuracy),
        location=location,
        calculationSettings=CalculationSettings(
            zodiac="Sidereal",
            ayanamsa=ayanamsa,
            nodeMode="Mean Node",
            houseMode="Whole Sign from Lagna",
            engine="vedic-calculator / pysweph",
            ephemeris="Swiss Ephemeris",
            dashaSource=raw_chart.get("dasha_source", "vendor/vedic-calculator"),
            calculatorVersion="vedic-calculator v0.5",
            calculatorCommit=settings.calculator_commit,
            calculatedAt=datetime.now().astimezone().isoformat(timespec="seconds"),
        ),
        lagna=lagna,
        planets=planets,
        houses=_houses(raw_chart) if raw_chart.get("lagna") else [],
        dashas=_dashas(raw_chart),
        transits=_transits(raw_transit, warnings),
        validations=validations,
        warnings=warnings,
    )
