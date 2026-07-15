# Development Plan

## Phase 0 Findings

- Current workspace was an empty git repository.
- `vedic-calculator` was imported to `vendor/vedic-calculator`.
- Source commit: `64691ead9f29e9d0c2248b6459a37f3963c38883`.
- Required files exist: `SKILL.md`, `engine.py`, `transit.py`, `formatter.py`, `setup_env.py`, `check_env.py`.
- `calculate_full_chart` and `calc_transit` signatures match the development document.
- Calculator settings are True Chitrapaksha sidereal and Mean Node.

## Risks

- Production location data requires AMap key and manual coordinate review.
- The checked-in development location seed has expanded city coverage for testing, but production should still be generated from AMap data when possible.
- Calculator dependencies are Python C-extension heavy and must be installed with `setup_env.py`.
- On this Windows OneDrive path, calculator dependencies import successfully and API smoke calculation returns real chart facts. Heavy full-chart checks may still be slower than the MVP route because they compute analysis-only blocks.
- License review is a release blocker.
- The API uses a lightweight calculator MVP route; future work should keep full-chart and MVP routes clearly separated.

## Next

1. Install calculator environment.
2. Run `check_env.py`.
3. Generate full location catalog with AMap.
4. Run API tests.
5. Validate the miniapp in WeChat DevTools.
