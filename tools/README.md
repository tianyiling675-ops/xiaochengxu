# Location Tools

```bash
$env:AMAP_KEY="..."
python tools/sync_amap_districts.py
python tools/build_location_catalog.py
python tools/validate_location_catalog.py data/location_catalog.json
python tools/sync_location_catalog_to_miniapp.py
```

Runtime miniapp and API code must not call AMap.
