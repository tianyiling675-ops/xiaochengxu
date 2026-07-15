from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, field_validator

from app.schemas.location import LocationInfo


class BirthInfo(BaseModel):
    date: date
    time: str = Field(pattern=r"^\d{2}:\d{2}$")
    timeAccuracy: Literal["exact"] = "exact"

    @field_validator("time")
    @classmethod
    def valid_time(cls, value: str) -> str:
        hour, minute = [int(part) for part in value.split(":")]
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError("invalid birth time")
        return value


class ChartCalculateRequest(BaseModel):
    birth: BirthInfo
    location: LocationInfo
