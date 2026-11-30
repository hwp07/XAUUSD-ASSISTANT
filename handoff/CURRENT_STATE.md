# Current State / Handoff

**Date context:** 2026-11-30 (verified against local repository).

## Project
XAUUSD Continuous Research Assistant — research-only, Exness MT5 `XAUUSDm`, M15/H1/H4/D1.

## Verified repository baseline (2026-11-30)
- **Git state:** Branch `main`, no commits yet (all repository files are currently untracked).
- **Application & tests present:** `app/` (`main.py`, `monitor.py`, `api/`, `core/`, `db/`, `models/`, `schemas/`, `services/` including `mt5_feed.py`, `ingestion.py`, `market_state_engine.py`, `key_zone_engine.py`) and `tests/` (7 test files).
- **Unit/API test baseline:** `python -m pytest -q` executed on 2026-11-30 → **22 passed in 1.16s** (note: bare `pytest` without `python -m` fails collection with `ModuleNotFoundError: No module named 'app'`).
- **Governance & Skill Standard:** Project Operating System v1 and `SKILL_ENGINEERING_STANDARD.md` v1.0 are unified (see `AGENTS.md`, `README.md`, `rules/skill-governance.md`, `skills/README.md`, and `decisions/0001-unified-pos-and-ses.md`).
- **Skills status:** All 10 skills in `skills/` conform structurally to SES v1.0 and are labeled `Draft` in `skills/README.md` and `audit/skill-reviews/` pending 5-scenario SES execution testing.
- **Audit placeholders:** `audit/A0-baseline/README.md` and `audit/A1-data-integrity/README.md` remain placeholders; no verified A0/A1 report files are committed yet.
- **Runtime / live MT5 / production DB:** `Not verified` (tests use SQLite `test_research.db` via `tests/test_api.py`; live MT5 and PostgreSQL runtime behavior not verified).

## Next task
1. **Phase 1 — A1.1 Data Validation Contract:** Finalize `specs/data-contract.md` (source semantics, invariants, rejection/quarantine policy, diagnostic categories, and acceptance tests) and reconcile `audit/A0-baseline/` and `audit/A1-data-integrity/` against actual `app/` code.
2. **Governance follow-up (parallel/as needed):** Create initial git baseline commit (if desired by user) and execute 5-scenario SES tests (`audit/skill-reviews/`) to promote `Draft` skills to `Approved`.

## Immediate onboarding checklist for next agent
- Read `AGENTS.md`, `README.md`, `handoff/CURRENT_STATE.md`, and `roadmap/ROADMAP.md`.
- Check `git status` and branch.
- Run `python -m pytest -q` to confirm baseline before editing.
- Consult `skills/README.md` and follow the relevant `skills/<name>/SKILL.md` workflow.
- Check DB configuration (`.env` / `app/core/config.py`) and migration status before any persistence work.

## Unknowns
- Runtime PostgreSQL / production DB schema and migration status.
- Live Exness MT5 feed behavior and actual dataset quality.
- Whether `app/services/key_zone_engine.py` and `market_state_engine.py` fully satisfy all Phase 2/3 temporal & measurement requirements beyond the 22 existing tests.
