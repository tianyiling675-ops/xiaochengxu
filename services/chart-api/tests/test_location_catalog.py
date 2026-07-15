from pathlib import Path

from app.core.config import settings
from app.services.location_catalog import LocationCatalog


def test_location_catalog_resolves_anchor():
    catalog = LocationCatalog(Path(settings.location_catalog_path))
    location = catalog.resolve("110100", "110100_center")
    assert location.provinceName == "北京市"
    assert location.displayLabel == "中心城区（39.9050, 116.4053）"
    assert location.latitude == 39.904989
    assert location.longitude == 116.405285
