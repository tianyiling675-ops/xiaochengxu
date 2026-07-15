from __future__ import annotations

import importlib
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class CalculatorStatus:
    available: bool
    source: str
    commit: str
    pyswephAvailable: bool
    pyjhoraAvailable: bool
    error: str | None = None


class CalculatorAdapter:
    def __init__(self, scripts_dir: Path, commit: str):
        self.scripts_dir = scripts_dir
        self.commit = commit
        self.calculate_full_chart = None
        self.calc_transit = None
        self._load_error: str | None = None

    def _ensure_path(self) -> None:
        scripts = str(self.scripts_dir)
        if scripts not in sys.path:
            sys.path.insert(0, scripts)

    def load(self) -> None:
        if self.calculate_full_chart and self.calc_transit:
            return
        self._ensure_path()
        try:
            engine = importlib.import_module("engine")
            transit = importlib.import_module("transit")
            self.calculate_full_chart = getattr(engine, "calculate_mvp_chart", engine.calculate_full_chart)
            self.calc_transit = transit.calc_transit
            self._load_error = None
        except Exception as exc:  # pragma: no cover - depends on local native deps
            self._load_error = str(exc)
            raise

    def status(self) -> CalculatorStatus:
        pysweph_ok = False
        pyjhora_ok = False
        error = self._load_error
        try:
            self._ensure_path()
            importlib.import_module("swisseph")
            pysweph_ok = True
        except Exception as exc:  # pragma: no cover
            error = str(exc)
        try:
            importlib.import_module("jhora")
            pyjhora_ok = True
        except Exception as exc:  # pragma: no cover
            error = error or str(exc)
        available = pysweph_ok and pyjhora_ok and self.scripts_dir.exists()
        return CalculatorStatus(
            available=available,
            source="vendor/vedic-calculator",
            commit=self.commit,
            pyswephAvailable=pysweph_ok,
            pyjhoraAvailable=pyjhora_ok,
            error=error,
        )

    def calculate(self, *, year: int, month: int, day: int, hour: int, minute: int, lat: float, lon: float, tz_str: str) -> tuple[dict, dict]:
        self.load()
        raw_chart = self.calculate_full_chart(
            year=year,
            month=month,
            day=day,
            hour=hour,
            minute=minute,
            lat=lat,
            lon=lon,
            tz_str=tz_str,
        )
        raw_transit = self.calc_transit(
            raw_chart["lagna"]["sign_idx"],
            raw_chart["planets"]["Moon"]["sign_idx"],
            tz_str,
            include_future_ingress=False,
        )
        return raw_chart, raw_transit
