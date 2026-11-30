---
name: measurement-audit
description: Audit deterministic measurement engines (Market State Engine, Key Zone Engine) for definition clarity, parameter provenance, edge cases, reproducibility, and absence of unvalidated predictive claims. Activate during Phase 3 (C1/C2) or when modifying engine logic.
---

# Skill: Measurement Engine Audit

**Status:** Draft (pending SES v1.0 5-scenario testing)
**Version:** 1.0.0

## 1. Purpose
Verify that measurement engines produce deterministic, reproducible, well-bounded descriptive observations with explicit provenance and no unvalidated predictive claims.

## 2. Trigger / activation conditions
- Conducting Phase 3 (`C1`/`C2`) audits.
- Reviewing changes to `market_state_engine`, `key_zone_engine`, clustering, confluence, or scoring/classification logic.

## 3. Preconditions and required inputs
- Read `specs/market-state-engine.md`, `specs/key-zone-engine.md`, `rules/temporal-integrity.md`, and `rules/research-validity.md`.
- Target engine code and unit/regression tests.

## 4. Workflow
1. Reconcile engine implementation against `specs/market-state-engine.md` and `specs/key-zone-engine.md`.
2. Check input assumptions (minimum bars, missing bars, flat/constant price, NaN/inf handling).
3. Check parameter provenance and versioning (thresholds treated as research parameters, not validated constants).
4. Check geometry/clustering/confluence rules (bounded zone width, no transitive chaining bloat, timeframe deduplication, provenance preservation).
5. Verify output provenance (input window, `data_through` timestamp, definitions/version) and ensure descriptive measurements are not labeled as predictive signals or confidence scores without validation.
6. **Decision point**: if code behavior diverges from spec or lacks edge-case tests, record finding and required remediation/test before approving.

## 5. Constraints / boundaries
- Defer to `rules/project-scope.md`, `rules/research-validity.md`, and `specs/architecture.md` (engines must not silently fetch data or write unrelated side effects).
- Do not tune thresholds to make historical outputs look more attractive.

## 6. Verification and evidence
- Cite exact engine functions, edge-case test results, and spec-to-code reconciliation status.

## 7. Failure handling / escalation
- If an engine contains unvalidated heuristics presented as scores/signals, flag as a governance/research-validity violation and escalate for spec/ADR resolution.

## 8. Expected output format
Measurement audit summary covering:
- Spec-to-code reconciliation
- Edge-case & determinism review
- Provenance & claim-boundary review
- Findings & required tests

## 9. References
- `specs/market-state-engine.md`
- `specs/key-zone-engine.md`
- `specs/architecture.md`
- `rules/research-validity.md`
