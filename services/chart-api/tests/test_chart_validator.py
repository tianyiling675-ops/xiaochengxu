from app.services.chart_validator import validate_raw_chart


def point(longitude, house=1, pada=1):
    return {
        "longitude": longitude,
        "house": house,
        "nakshatra": {"pada": pada},
    }


def test_validate_raw_chart_happy_path():
    chart = {
        "lagna": point(100),
        "planets": {
            "Sun": point(10),
            "Moon": point(20),
            "Mars": point(30),
            "Mercury": point(40),
            "Jupiter": point(50),
            "Venus": point(60),
            "Saturn": point(70),
            "Rahu": point(80),
            "Ketu": point(260),
        },
        "sav": {
            "Aries": 36,
            "Taurus": 34,
            "Gemini": 22,
            "Cancer": 28,
            "Leo": 34,
            "Virgo": 29,
            "Libra": 29,
            "Scorpio": 25,
            "Sagittarius": 32,
            "Capricorn": 20,
            "Aquarius": 26,
            "Pisces": 22,
        },
    }
    result = validate_raw_chart(chart)
    assert result.planetCountOk is True
    assert result.rahuKetuOppositionOk is True
    assert result.savTotal == 337
    assert result.savTotalOk is True
