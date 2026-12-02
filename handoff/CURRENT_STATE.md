# Current State / Handoff

**Date context:** 2026-12-02 (verified against local repository).

## Project
XAUUSD Continuous Research Assistant — research-only, Exness MT5 `XAUUSDm`, M15/H1/H4/D1.

## Verified repository baseline (2026-11-30)
- **Git state:** Branch `main`, baseline commit `4a2ea37` (`chore: baseline repository with unified POS v1 and SES v1.0`), plus uncommitted A1.1 changes.
- **Phase 1 — A1.1 (Implemented & Unit/Integration Tested):**
  - `specs/data-contract.md` finalized for A1.1 candle validation invariants and rejection policy.
  - `app/services/validation.py` added (`validate_candle`, `validate_candle_batch`, `ValidationFailure`).
  - `app/services/ingestion.py` and `app/monitor.py` integrated with the validation gate (rejects malformed/duplicate-in-batch rows without silent normalization, preserves backward-compatible summary keys).
  - `tests/test_validation.py` (8 tests) and `tests/test_ingestion.py` (2 tests, mocked feed + SQLite) added.
- **Quick bugfix (Implemented & Tested):**
  - `app/schemas/research.py`: aligned default `symbol` on `HypothesisCreate` and `MarketStateCreate` to `settings.mt5_symbol` (`"XAUUSDm"`).
  - `tests/test_api.py`: added `test_default_symbol_aligns_with_settings` verifying schema defaults and `POST`/`GET` round-trips for `/market-state` and `/hypotheses`.
- **Phase 1 — A2 (Implemented & Unit/Integration Tested):**
  - `specs/data-contract.md` updated with A2 gap classification (`session_gap` vs `suspicious_gap`) and per-timeframe freshness contract.
  - `app/services/data_health.py` added (`classify_gap`, `detect_gaps`, `assess_timeframe_health`, `build_data_health_report`).
  - `app/main.py` updated with read-only `GET /health/data` endpoint.
  - `tests/test_data_health.py` (7 tests) added covering contiguous series, weekend/daily rollover session gaps, suspicious/sub-interval gaps, freshness boundaries, and `/health/data`.
- **Router structure refactor (Implemented & Tested):**
  - Moved all FastAPI endpoints from `app/main.py` into `app/router/` (`health.py`, `market_data.py`, `research.py`, exported via `app/router/__init__.py`).
  - `app/main.py` now only initializes `FastAPI` (with `lifespan`) and calls `app.include_router(...)`.
- **Phase 2 — B1/B2 (Implemented & Unit/Integration Tested):**
  - `specs/key-zone-engine.md` and `specs/market-state-engine.md` finalized for B1/B2 point-in-time ATR and `as_of` reconstruction semantics.
  - `app/services/key_zone_engine.py`: added `compute_atr14_series`, switched clustering/zone padding/`_observe_zone` normalization to point-in-time ATR (eliminating endpoint ATR look-ahead), and added `as_of` filtering in `build_key_zone_snapshot`.
  - `app/services/market_state_engine.py`: added `as_of` filtering in `build_market_snapshot`.
  - `app/router/research.py`: added optional `as_of` query parameter to `/research/market-snapshot` and `/research/key-zones`.
  - `tests/test_temporal_integrity.py` (4 tests) added verifying point-in-time ATR, invariance to future volatility shocks, `as_of` DB reconstruction, and API `as_of` params.
- **Audit hardening & cleanup (Implemented & Tested):**
  - `app/services/ingestion.py`: replaced N+1 per-candle `SELECT` check with a single batch `Candle.time.in_(...)` query.
  - `app/services/market_state_engine.py`: forced `structure="undetermined"` when `atr <= 0` and added `suspicious_gap` warnings via `detect_gaps`.
  - `app/services/key_zone_engine.py`: added `suspicious_gap` warnings in `analyze_zones` and `symbol` parameter validation in `build_key_zone_snapshot`.
  - Removed unused `app/api/` directory.
  - Added tests in `tests/test_market_state_engine.py`, `tests/test_temporal_integrity.py`, `tests/test_api.py`, and `tests/test_monitor.py`.
- **Phase 3 — C1/C2 (Implemented & Unit/Integration Tested):**
  - `specs/market-state-engine.md` and `specs/key-zone-engine.md` updated with `definition_version` and `input_window` provenance contracts.
  - `app/services/market_state_engine.py`: unified `TIMEFRAMES` from `mt5_feed`, normalized swing/`data_through` timestamps to UTC, and added `definition_version` (`"market_state_v1"`) + `input_window`.
  - `app/services/key_zone_engine.py`: normalized UTC keys (`_utc_iso`) for `row_index`/`formed_after`/`data_through` and added `definition_version` (`"key_zone_v1"`) + `input_window`.
  - `tests/test_measurement_integrity.py` (4 tests) added covering provenance across all 4 timeframes, naive-datetime UTC normalization, `equal_within_noise`, and confluence intersection/non-score invariants.
- **Test baseline:** `python -m pytest -q` executed on 2026-12-02 after final code/test edit → **53 passed in 2.26s** (49 existing + 4 new Phase 3 measurement integrity tests).
- **Governance & Skill Standard:** Unified POS v1 + `SKILL_ENGINEERING_STANDARD.md` v1.0; all 10 skills remain `Draft` in `skills/README.md` and `audit/skill-reviews/` pending 5-scenario SES tests.
- **Runtime / live MT5 / production DB:** `Not verified` (tests use SQLite `test_research.db` and in-memory SQLite with mocked MT5 feed).

## Next task
1. **Phase 4 — D1/D2 (Research foundation):** Explicit event definitions, hypothesis evaluation protocol, and chronological out-of-sample validation (`experiments/` + service/API).
2. **Runtime verification (when MT5/DB available):** Validate live Exness MT5 session/rollover timestamps and PostgreSQL schema/migrations.

## Immediate onboarding checklist for next agent
- Read `AGENTS.md`, `README.md`, `handoff/CURRENT_STATE.md`, and `roadmap/ROADMAP.md`.
- Check `git status` and `git diff`.
- Run `python -m pytest -q` to confirm baseline before editing.
- Consult `skills/README.md` and follow the relevant `skills/<name>/SKILL.md` workflow.

## Unknowns
- Runtime PostgreSQL / production DB schema and migration status.
- Live Exness MT5 feed behavior and actual dataset quality.
- Whether `app/services/key_zone_engine.py` and `market_state_engine.py` fully satisfy all Phase 2/3 temporal & measurement requirements beyond existing tests.
