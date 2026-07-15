from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

from app.schemas.location import LocationInfo


class BirthResult(BaseModel):
    inputDate: str
    inputTime: str
    timeAccuracy: Literal["exact"]


class CalculationSettings(BaseModel):
    zodiac: str
    ayanamsa: str
    nodeMode: str
    houseMode: str
    engine: str
    ephemeris: str
    dashaSource: str | None = None
    calculatorVersion: str | None = None
    calculatorCommit: str | None = None
    calculatedAt: str


class NakshatraInfo(BaseModel):
    name: str
    pada: int
    lord: str | None = None


class ChartPoint(BaseModel):
    id: str
    nameZh: str
    nameEn: str
    sign: str
    signZh: str | None = None
    signIndex: int
    longitude: float
    degreeInSign: float
    degreeText: str
    house: int | None = None
    retrograde: bool | None = None
    nakshatra: NakshatraInfo | None = None


class HouseInfo(BaseModel):
    house: int
    sign: str
    signZh: str | None = None
    signIndex: int
    occupants: list[str]


class DashaPeriod(BaseModel):
    lord: str
    start: str
    end: str


class DashaSummary(BaseModel):
    currentMahadasha: DashaPeriod | None = None
    currentAntardasha: DashaPeriod | None = None


class TransitPoint(BaseModel):
    id: str
    nameZh: str
    sign: str
    signZh: str | None = None
    longitude: float | None = None
    degreeText: str | None = None
    houseFromLagna: int | None = None
    houseFromMoon: int | None = None
    retrograde: bool | None = None


class TransitSummary(BaseModel):
    calculatedAt: str
    planets: list[TransitPoint]


class ChartValidations(BaseModel):
    planetCountOk: bool
    rahuKetuOppositionOk: bool
    longitudeRangeOk: bool
    houseRangeOk: bool
    nakshatraPadaRangeOk: bool
    savTotal: int | None = None
    savTotalOk: bool | None = None


class ChartResult(BaseModel):
    chartId: str
    birth: BirthResult
    location: LocationInfo
    calculationSettings: CalculationSettings
    lagna: ChartPoint | None
    planets: list[ChartPoint]
    houses: list[HouseInfo]
    dashas: DashaSummary | None
    transits: TransitSummary | None
    validations: ChartValidations
    warnings: list[str]
