# Calculation Policy

Source checked from `CNWU16/vedic-astro-skills` at commit `64691ead9f29e9d0c2248b6459a37f3963c38883`.

## Actual Function Signatures

```python
calculate_full_chart(year, month, day, hour, minute, lat, lon, tz_str="Asia/Kolkata")
```

```python
calculate_mvp_chart(year, month, day, hour, minute, lat, lon, tz_str="Asia/Kolkata")
```

```python
calc_transit(lagna_sign_idx, moon_sign_idx, tz_str="Asia/Kolkata", include_future_ingress=False)
```

## Actual Calculation Settings

- Zodiac: Sidereal
- Ayanamsa: True Chitrapaksha / `swe.SIDM_TRUE_CITRA`
- Node: Mean Node / `swe.MEAN_NODE`
- House mode: Whole Sign from Lagna for displayed planet houses
- Lagna calculation: Swiss Ephemeris `houses_ex(..., b"W", FLG_SIDEREAL)` for ascendant longitude
- Engine: `vedic-calculator` using `pysweph`, PyJHora, dashaflow
- Dasha source: PyJHora native wrapper
- SAV/BAV source: PyJHora native wrapper
- Formatter: `formatter.py` is for Markdown `structured_data.md`; the miniapp uses raw dict normalization instead.
- API route: the miniapp API uses `calculate_mvp_chart` when present, so it only computes MVP facts and skips heavy analysis-only blocks such as Shadbala, divisional chart detail, and SAV/BAV detail.

## Normalization Rule

The FastAPI service maps raw calculator dictionaries to `ChartResult`. If raw fields are missing, the normalizer records warnings. It must not synthesize astrology facts.

## Known Transit Difference

`transit.py::calc_transit` returns the nine main transit planets needed by the MVP result page. Future ingress tables are disabled by default because the miniapp does not display them.
