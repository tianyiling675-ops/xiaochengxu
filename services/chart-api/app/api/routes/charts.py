from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, Request
from pydantic import ValidationError

from app.core.errors import ApiError
from app.schemas.chart_request import ChartCalculateRequest
from app.services.chart_normalizer import normalize_chart


router = APIRouter()


@router.post("/charts/calculate")
def calculate_chart(payload: ChartCalculateRequest, request: Request):
    catalog = request.app.state.location_catalog
    adapter = request.app.state.calculator
    location = catalog.resolve(payload.location.cityAdcode, payload.location.anchorId)
    hour, minute = [int(part) for part in payload.birth.time.split(":")]
    chart_id = f"chart_{uuid4().hex[:12]}"
    try:
        raw_chart, raw_transit = adapter.calculate(
            year=payload.birth.date.year,
            month=payload.birth.date.month,
            day=payload.birth.date.day,
            hour=hour,
            minute=minute,
            lat=location.latitude,
            lon=location.longitude,
            tz_str=location.timezoneId,
        )
        return normalize_chart(chart_id, payload.birth, location, raw_chart, raw_transit).model_dump()
    except ValueError as exc:
        message = str(exc)
        if "重复时段" in message:
            raise ApiError("ambiguous_local_time", "该出生时间位于当地夏令时切换的重复时段，请确认具体记录时间。")
        if "不存在" in message or "跳过时段" in message:
            raise ApiError("nonexistent_local_time", "该出生时间位于当地夏令时切换的跳过时段，请确认具体记录时间。")
        raise ApiError("calculation_failed", "排盘失败，请稍后重试。")
    except ValidationError as exc:
        raise ApiError("normalization_failed", "排盘结果格式化失败。", details=exc.errors())
    except ImportError as exc:
        raise ApiError("calculator_unavailable", "排盘引擎依赖不可用，请先初始化 calculator 环境。", details=str(exc), status_code=503)
    except Exception:
        raise ApiError("calculation_failed", "排盘失败，请稍后重试。")
