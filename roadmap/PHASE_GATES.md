# Phase Exit Criteria (Gate Checklist)

Each phase in `roadmap/ROADMAP.md` has three verification gates before it can be marked fully closed:
1. **Spec & Governance Gate** — contracts in `specs/` and decisions in `decisions/` are updated and reconciled.
2. **Code & Automated Test Gate** — implementation complete and deterministic unit/integration tests pass.
3. **Runtime & Evidence Gate** — verified against actual runtime environment (live MT5 / production DB / historical dataset), or explicitly marked `Not verified` if pending.

A phase with passing unit tests but unverified runtime/DB behavior is **Code/Test Complete (`Tested`)**, **not `Runtime-verified`**.

---

## Phase 0 — Governance and Baseline
- **Exit criteria:**
  - Operating system (`AGENTS.md`, `rules/`, `specs/`, `templates/`, `skills/`, `handoff/CURRENT_STATE.md`) installed and reconciled.
  - Baseline repository, branch, dependencies, and test suite verified.
- **Current status:** `Tested` (baseline commit `4a2ea37`, POS v1 + SES v1.0 active).

---

## Phase 1 — Data Foundation (A0, A1, A2, Runtime Data/DB)
- **Exit criteria:**
  - `specs/data-contract.md` defines candle schema, A1.1 validation invariants, rejection policy, and A2 gap/freshness rules.
  - Validation gate (`app/services/validation.py`) rejects malformed/duplicate rows without silent normalization.
  - Gap & freshness diagnostics (`app/services/data_health.py`, `GET /health/data`) classify `session_gap` vs `suspicious_gap` and `empty`/`fresh`/`stale`.
  - Unit & integration tests pass for normal, invalid, duplicate, gap, and freshness cases.
  - **Runtime gate:** Live Exness MT5 `XAUUSDm` ingestion + PostgreSQL schema/migration verified on actual runtime data.
- **Current status:**
  - A0 / A1.1 / A2 Code & Tests: **`Implemented` & `Tested`** (`tests/test_validation.py`, `tests/test_ingestion.py`, `tests/test_data_health.py`).
  - Runtime MT5 & PostgreSQL schema/migrations: **`Not verified`**.

---

## Phase 2 — Temporal Foundation (B1, B2)
- **Exit criteria:**
  - `specs/key-zone-engine.md` and `specs/market-state-engine.md` define UTC normalization, pivot confirmation lag (`i + 2`), point-in-time `atr14`, zone `formed_after`, and `as_of` reconstruction.
  - No endpoint ATR look-ahead in zone clustering, bounds, or reaction excursion normalization.
  - `build_market_snapshot` and `build_key_zone_snapshot` (plus `/research/*` endpoints) support `as_of` filtering (`Candle.time <= as_of`).
  - **Look-ahead & truncation invariance tests pass:** appending volatile future bars does not alter past zone bounds, `formed_after`, `formation_atr14`, or completed reaction episodes; `as_of=T` DB queries ignore `time > T`.
  - **Runtime gate:** Walk-forward / `as_of` spot-check verified on real persisted `XAUUSDm` candles (`data_through <= T`, `formed_after <= T`, `episodes[].at <= T`).
- **Current status:**
  - B1 / B2 Code & Tests: **`Implemented` & `Tested`** (`tests/test_temporal_integrity.py`, `tests/test_observation_integrity.py`).
  - Real `XAUUSDm` DB walk-forward check: **`Not verified`**.

---

## Phase 3 — Measurement Integrity (C1, C2, Confluence)
- **Exit criteria:**
  - `Market State Engine` (C1) handles edge cases deterministically: sparse/missing bars, zero-range/zero-ATR candles, equal swings, and explicit provenance/versioning.
  - `Key Zone Engine` (C2) verifies geometry, bounded clustering, censoring, non-overlapping horizons, and confluence provenance without transitive chaining.
  - No uncalibrated score, strength rating, or implicit predictive claim in outputs.
  - Edge-case and consistency tests pass across all 4 timeframes (`M15`, `H1`, `H4`, `D1`).
- **Current status:**
  - C1 / C2 Code & Tests: **`Implemented` & `Tested`** (`tests/test_measurement_integrity.py`, `tests/test_market_state_engine.py`, `tests/test_key_zone_clustering.py`, `tests/test_zone_observations.py`, `tests/test_observation_integrity.py`).
  - Real `XAUUSDm` DB measurement check: **`Not verified`**.

---

## Phase 4 — Research Foundation (D1, D2)
- **Exit criteria:**
  - Explicit, versioned event definitions and hypothesis evaluation protocol (`experiments/`).
  - Chronological train/validation/out-of-sample splits (no random shuffling of time series).
  - Sample size, selection rules, uncertainty intervals, limitations, and multiple-testing controls disclosed in every finding.
- **Current status:** **`Pending`**.

---

## Phase 5 — Research Assistant Delivery
- **Exit criteria:**
  - Reliable API, monitoring loop (`app/monitor.py`), reporting, and optional Telegram notifications (strictly research-only, `execution_enabled: False`).
  - Operational reliability, health checks, and migration-backed DB persistence verified.
- **Current status:** **`Pending`** (core API/router & read-only monitor exist; production hardening pending).

---

## Phase 6 — Future Extensions
- **Exit criteria:**
  - Explicit scope approval before adding ML/AI or additional instruments beyond `XAUUSDm`.
  - Phases 1–4 baselines and out-of-sample evaluation mature before ML experimentation.
- **Current status:** **`Deferred`**.

