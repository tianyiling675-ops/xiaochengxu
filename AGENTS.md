# Agent Notes

## Product Boundary

Build only the MVP text-based Vedic chart tool:

- Birth date and exact birth time input.
- Province -> city -> anchor location selection.
- Backend validates the anchor against `location_catalog.json`.
- Backend calls `vendor/vedic-calculator`.
- Frontend displays factual chart data only.

Do not add AI interpretation, prediction, reports, PDF/image/JHora import, relationship/career analysis, synastry, rectification, map picking, Taiwan, overseas cities, account system, or server-side chart history.

## Calculation Rule

All chart facts must come from `vendor/vedic-calculator`. Application code may normalize and validate calculator output, but must not invent missing astrology facts.

## Coordinates

AMap returns `longitude,latitude`; internal catalog and UI use `latitude,longitude`.

## Sensitive Data

Do not log full birth date + birth time + coordinates together. API logs should use chart IDs, durations, and error types only.
