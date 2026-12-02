# Project Roadmap

Priority is dependency-based, not feature-driven. Reassess after each phase.
See `roadmap/PHASE_GATES.md` for the formal exit criteria (gate checklist) required to close each phase.

## Phase 0 — Governance and baseline
- Install and reconcile this operating pack.
- Confirm repo, environment, branch, dependencies, current tests.
- Create baseline snapshot and change log.

## Phase 1 — Data foundation
- A0 baseline audit (static baseline previously reported; verify artifacts and repo).
- A1 data integrity contract, implementation and tests.
- A2 gaps, freshness, recovery and source-health diagnostics.
- Validate runtime data and DB schema.

## Phase 2 — Temporal foundation
- B1 timestamp, pivot, ATR, formation and observation semantics.
- B2 point-in-time reconstruction and look-ahead tests.

## Phase 3 — Measurement integrity
- C1 Market State Engine definitions and tests.
- C2 Key Zone geometry, clustering, reactions, censoring and point-in-time validity.
- Confluence provenance and consistency.

## Phase 4 — Research foundation
- D1 event definitions and hypothesis evaluation protocol.
- D2 chronological validation, robustness, uncertainty and multiple-testing controls.

## Phase 5 — Research assistant delivery
- API, monitoring, reporting, optional Telegram.
- UX and operational reliability.

## Phase 6 — Future extensions
- Consider ML/AI only when data, definitions, baselines and evaluation are mature.
- Consider additional instruments only with explicit scope decision.

Roadmap items are not claims of implementation.
