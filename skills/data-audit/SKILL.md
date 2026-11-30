---
name: data-audit
description: Audit MT5 feed behavior, candle schema, numeric invariants, timestamps, deduplication, gaps, freshness, error handling, and ingestion idempotency. Activate during Phase 1 (A0/A1/A2) or whenever investigating data-quality or ingestion issues.
---

# Skill: Data Integrity Audit

**Status:** Draft (pending SES v1.0 5-scenario testing)
**Version:** 1.0.0

## 1. Purpose
Identify and document data-integrity, ingestion, persistence, and source-health risks before downstream engines or research rely on the data.

## 2. Trigger / activation conditions
- Conducting or updating `A0`, `A1`, or `A2` audits (`audit/`).
- Investigating suspect candles, missing bars, duplicate rows, or MT5 ingestion failures.

## 3. Preconditions and required inputs
- Read `rules/data-integrity.md`, `specs/data-contract.md`, `specs/architecture.md`, and `audit/audit-index.md`.
- Access to source-adapter, validation, ingestion, model, and test files (and DB/MT5 only if runtime audit is explicitly requested).

## 4. Workflow
1. Inspect feed/source adapter (`mt5_feed`), validation, ingestion, persistence models, and monitoring code.
2. Audit against `rules/data-integrity.md` and `specs/data-contract.md`:
   - Instrument/source metadata & candle closure semantics
   - Finite numeric values, OHLC invariants, nonnegative volume, tick-volume semantics
   - Timestamp validity, timezone normalization, ordering, and `(symbol, timeframe, timestamp)` uniqueness
   - Empty/partial/error source responses, transaction boundaries, and ingestion idempotency
   - Gap classification (legitimate session breaks vs suspicious gaps) and per-timeframe freshness diagnostics
3. Inspect existing tests for coverage of invalid rows, duplicates, empty/partial feeds, and DB errors.
4. **Decision point**: separate **Static review** findings from **Runtime verification**; do not claim runtime/DB/MT5 behavior without executing against the target environment.
5. Record findings with Finding IDs, severity, file/line evidence, impact, remediation, and acceptance criteria in `audit/`.

## 5. Constraints / boundaries
- Defer to `AGENTS.md`, `rules/data-integrity.md`, and `specs/data-contract.md`.
- Do not modify application code during an audit unless separately authorized.
- Never silently normalize malformed rows into valid-looking data.

## 6. Verification and evidence
- Cite exact file paths, line numbers, and executed test/query commands.
- Explicitly label runtime DB and live MT5 status as `Runtime-verified` or `Not verified`.

## 7. Failure handling / escalation
- If `specs/data-contract.md` (`Draft`) is ambiguous on a source-specific rule (e.g., Exness MT5 candle closure or volume semantics), flag the ambiguity and propose a contract decision rather than guessing.

## 8. Expected output format
Structured audit report in `audit/` with:
- Scope & static vs runtime boundary
- Findings table (`ID | Severity | Location | Evidence | Impact | Remediation | Acceptance criteria`)
- Test & runtime verification status

## 9. References
- `rules/data-integrity.md`
- `specs/data-contract.md`
- `specs/architecture.md`
- `audit/audit-index.md`
- `audit/A1-data-integrity/README.md`
