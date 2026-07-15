# Chart Result Fields

The miniapp consumes the normalized `ChartResult` shape:

- `chartId`
- `birth`
- `location`
- `calculationSettings`
- `lagna`
- `planets`
- `houses`
- `dashas`
- `transits`
- `validations`
- `warnings`

No frontend page should read raw `vedic-calculator` keys directly.
