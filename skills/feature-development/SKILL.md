---
name: feature-development
description: Design, plan, implement, and verify a new capability or roadmap phase for the XAUUSD Continuous Research Assistant. Activate when adding new functionality, endpoints, engines, or data-pipeline stages aligned with roadmap/ROADMAP.md.
---

# Skill: Feature Development

**Status:** Draft (pending SES v1.0 5-scenario testing)
**Version:** 1.0.0

## 1. Purpose
Deliver incremental, spec-driven features that respect project scope, architectural boundaries, and point-in-time research integrity.

## 2. Trigger / activation conditions
- User requests a new capability or advances a phase in `roadmap/ROADMAP.md`.
- A `Draft` specification in `specs/` is ready to be finalized and implemented.

## 3. Preconditions and required inputs
- Onboarding completed and current baseline verified.
- Feature fits `rules/project-scope.md` (`XAUUSDm`, M15/H1/H4/D1, research-only, deterministic before ML).

## 4. Workflow
1. **Confirm scope and roadmap alignment**: verify against `rules/project-scope.md` and `roadmap/ROADMAP.md`.
2. **Define contract and architecture impact**: update or draft the relevant spec in `specs/` (inputs, outputs, invariants, failure modes, persistence/migrations, API schemas).
3. **Plan implementation**: fill out `templates/implementation-plan.md` including dependencies, risks, acceptance criteria, and test layers.
4. **Decision point**: obtain user approval for the plan (and any scope/schema/ADR changes) before writing code.
5. **Implement incrementally**: keep source adapter, validation, ingestion, persistence, measurement engines, and API cleanly separated per `specs/architecture.md`.
6. **Write and run tests**: cover normal, boundary, invalid-input, failure, and temporal/regression cases per `rules/testing-acceptance.md`.
7. **Review diff and checklist**: inspect `git diff` against `templates/review-checklist.md`.
8. **Update documentation**: update `specs/`, `roadmap/ROADMAP.md`, `handoff/CURRENT_STATE.md`, and create an ADR (`templates/decision-record.md`) if architecture/semantics changed.

## 5. Constraints / boundaries
- Defer to `AGENTS.md`, `rules/project-scope.md`, `specs/architecture.md`, and `rules/temporal-integrity.md`.
- Do not introduce auto-trading, live trade signals, new instruments, or premature ML without explicit scope approval.
- Use migrations for schema changes; do not rely on `create_all` as a long-term migration system.

## 6. Verification and evidence
- Execute relevant unit/integration tests and record exact commands and counts in `templates/test-report.md`.
- Mark unverified runtime/MT5/DB aspects explicitly as `Not verified`.

## 7. Failure handling / escalation
- If requirements conflict with `rules/project-scope.md` or `specs/`, stop and surface the conflict with options.
- If a dependency or migration risk is uncovered mid-implementation, pause and report before proceeding.

## 8. Expected output format
Use `templates/change-report.md` summarizing contract, implementation, test evidence, doc/ADR updates, limitations, and next steps.

## 9. References
- `AGENTS.md`
- `rules/project-scope.md`
- `rules/engineering-principles.md`
- `specs/architecture.md`
- `roadmap/ROADMAP.md`
- `templates/implementation-plan.md`
- `templates/decision-record.md`
- `templates/change-report.md`
