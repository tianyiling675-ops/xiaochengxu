from __future__ import annotations

from app.schemas.chart_response import ChartValidations


REQUIRED_PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]


def _opposition_ok(rahu: float, ketu: float) -> bool:
    diff = abs(((rahu - ketu + 180) % 360) - 180)
    return abs(diff - 180) < 0.01 or diff < 0.01


def validate_raw_chart(chart: dict) -> ChartValidations:
    planets = chart.get("planets", {})
    all_points = list(planets.values()) + ([chart["lagna"]] if chart.get("lagna") else [])
    sav = chart.get("sav") or {}
    sav_total = sum(int(sav.get(sign, 0)) for sign in SIGNS) if sav else None
    return ChartValidations(
        planetCountOk=all(name in planets for name in REQUIRED_PLANETS),
        rahuKetuOppositionOk=(
            "Rahu" in planets and "Ketu" in planets and _opposition_ok(planets["Rahu"]["longitude"], planets["Ketu"]["longitude"])
        ),
        longitudeRangeOk=all(0 <= float(point.get("longitude", -1)) < 360 for point in all_points),
        houseRangeOk=all(1 <= int(point.get("house", 1)) <= 12 for point in all_points),
        nakshatraPadaRangeOk=all(1 <= int(point.get("nakshatra", {}).get("pada", 1)) <= 4 for point in all_points),
        savTotal=sav_total,
        savTotalOk=(sav_total == 337) if sav_total is not None else None,
    )
