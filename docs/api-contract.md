# API Contract

## Health

`GET /api/v1/health`

Returns service, calculator, and location catalog status.

## Location Catalog

`GET /api/v1/locations/catalog`

Returns the bundled location catalog.

## Calculate Chart

`POST /api/v1/charts/calculate`

```json
{
  "birth": {
    "date": "1995-06-18",
    "time": "14:35",
    "timeAccuracy": "exact"
  },
  "location": {
    "provinceName": "北京市",
    "cityName": "北京市",
    "cityAdcode": "110000",
    "anchorId": "110000_center",
    "anchorLabel": "中心城区",
    "latitude": 39.9042,
    "longitude": 116.4074,
    "timezoneId": "Asia/Shanghai",
    "precisionLevel": "city_anchor",
    "coordinateSource": "manual_anchor"
  }
}
```

The backend ignores caller-provided coordinates after validation and uses the catalog anchor values.

## Error Shape

```json
{
  "error": {
    "code": "calculation_failed",
    "message": "排盘失败，请稍后重试。",
    "details": null
  }
}
```
