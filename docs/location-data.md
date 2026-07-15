# Location Data

Runtime code uses only `location_catalog.json`.

Build flow:

1. `tools/sync_amap_districts.py` fetches AMap district data.
2. `tools/build_location_catalog.py` merges generated city centers with manual anchor overrides.
3. `tools/validate_location_catalog.py` validates coordinates, Taiwan exclusion, timezone IDs, and display labels.
4. `tools/sync_location_catalog_to_miniapp.py` copies the validated catalog into the miniapp JSON and TypeScript data files.

The checked-in development seed currently includes 40 cities for local testing and early demos. It is not a substitute for a production AMap-generated catalog if broader city coverage is required.

AMap district API was checked against the current public documentation endpoint:

- https://lbs.amap.com/api/webservice/guide/api/district

Parameters used by the tool:

- `keywords=中国`
- `subdistrict=2`
- `extensions=base`
- `output=JSON`
- `key=<AMAP_KEY>`

AMap center values are parsed from `longitude,latitude` into internal `latitude,longitude`.

Commands:

```bash
python tools/sync_amap_districts.py
python tools/build_location_catalog.py
python tools/validate_location_catalog.py data/location_catalog.json
python tools/sync_location_catalog_to_miniapp.py
```
