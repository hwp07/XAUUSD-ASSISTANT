---
name: temporal-audit
description: Audit timezone conventions, candle closure, pivot origin vs confirmation time, zone formation/availability time, point-in-time ATR, look-ahead leakage, censoring, and overlapping event windows. Activate during Phase 2/3 or when reviewing time-series logic.
---

# Skill: Temporal Integrity Audit

**Status:** Draft (pending SES v1.0 5-scenario testing)
**Version:** 1.0.0

## 1. Purpose
Guarantee point-in-time correctness so that no historical reconstruction, zone, measurement, or event outcome uses future information.

## 2. Trigger / activation conditions
- Conducting Phase 2 (`B1`/`B2`) or Phase 3 (`C1`/`C2`) temporal audits.
- Reviewing changes to pivot detection, ATR calculation, zone formation, confluence, or reaction/outcome windows.

## 3. Preconditions and required inputs
- Read `rules/temporal-integrity.md`, `specs/market-state-engine.md`, and `specs/key-zone-engine.md`.
- Target engine/service code and existing temporal tests.

## 4. Workflow
1. Trace all timestamp fields and timezone conventions from ingestion through engines and API outputs.
2. Verify separation of: pivot origin time, pivot confirmation time, zone formation time, observation time, data-through time, and outcome horizon.
3. Audit dynamic normalizers (e.g., ATR) to confirm point-in-time calculation at historical `T` rather than retrospective endpoint values.
4. Audit historical reconstruction: verify that at time `T`, only bars/pivots confirmed by `T` are visible.
5. Audit event windows and reactions for censoring, incomplete horizons, and unintended overlap/double-counting.
6. **Decision point**: if look-ahead or undocumented availability assumptions are found, classify severity as `Critical` or `High` and specify a falsifiable look-ahead test.
7. Document findings, evidence, and required point-in-time tests.

## 5. Constraints / boundaries
- Defer to `AGENTS.md` (Research integrity) and `rules/temporal-integrity.md`.
- Any retrospective recomputation must be explicitly versioned and labeled, never passed off as point-in-time knowledge.

## 6. Verification and evidence
- Cite exact functions, line ranges, and executed look-ahead/censoring tests (e.g., prefix-truncation invariance tests).

## 7. Failure handling / escalation
- If candle closure or confirmation semantics are undocumented in code/specs, halt approval and surface the gap for explicit specification.

## 8. Expected output format
Temporal audit report with:
- Timestamp & availability model summary
- Findings (`ID | Severity | File:Line | Leakage/Temporal Risk | Remediation | Required Test`)
- Verification status (`Tested` vs `Not verified`)

## 9. References
- `AGENTS.md`
- `rules/temporal-integrity.md`
- `specs/key-zone-engine.md`
- `specs/market-state-engine.md`
