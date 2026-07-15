from __future__ import annotations

import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[4]


class Settings:
    version = os.environ.get("CHART_API_VERSION", "0.1.0")
    calculator_commit = os.environ.get(
        "CHART_API_CALCULATOR_COMMIT",
        "64691ead9f29e9d0c2248b6459a37f3963c38883",
    )
    location_catalog_path = Path(
        os.environ.get("CHART_API_LOCATION_CATALOG", PROJECT_ROOT / "data" / "location_catalog.json")
    )
    calculator_scripts_dir = Path(
        os.environ.get(
            "CHART_API_CALCULATOR_SCRIPTS",
            PROJECT_ROOT / "vendor" / "vedic-calculator" / "scripts",
        )
    )


settings = Settings()
