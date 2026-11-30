---
name: bugfix
description: Investigate, isolate, fix, and regression-test a defect in the XAUUSD Continuous Research Assistant using evidence-based root-cause analysis. Activate when a test fails, runtime error occurs, or static/runtime audit identifies a concrete bug.
---

# Skill: Evidence-Based Bugfix

**Status:** Draft (pending SES v1.0 5-scenario testing)
**Version:** 1.0.0

## 1. Purpose
Resolve defects with minimal, verifiable changes while preserving research integrity, temporal correctness, and backward compatibility.

## 2. Trigger / activation conditions
- A failing test, exception, data-integrity violation, or temporal-leakage bug is reported or discovered.
- Explicit user request to fix a specific bug or audit finding.

## 3. Preconditions and required inputs
- Onboarding completed (`AGENTS.md`, `handoff/CURRENT_STATE.md`, relevant `rules/` and `specs/` read).
- Clear symptom, reproduction steps, or static/runtime evidence of the defect.

## 4. Workflow
1. **Reproduce or gather evidence**: inspect failing tests, logs, or exact code paths; do not guess root cause.
2. **Analyze root cause**: state root cause, confidence level, and plausible alternatives.
3. **Define scope and plan**: draft scope, out-of-scope, affected files, risks, and acceptance criteria using `templates/implementation-plan.md`.
4. **Decision point**: if implementation is not yet approved by the user, or if the fix changes a spec/contract/schema, wait for approval before editing.
5. **Implement minimal fix**: edit only the files required for the coherent fix; preserve unrelated comments and behavior.
6. **Add regression test**: write a deterministic test that fails before the fix and passes after it (covering boundary/invalid cases).
7. **Verify**: run targeted tests and the relevant regression suite; capture exact commands and counts.
8. **Review diff**: inspect `git diff` against `templates/review-checklist.md` for scope drift or unintended edits.
9. **Update docs and handoff**: update affected `specs/`, `decisions/`, and `handoff/CURRENT_STATE.md` if behavior or baseline changed.

## 5. Constraints / boundaries
- Defer to `AGENTS.md`, `rules/engineering-principles.md`, `rules/temporal-integrity.md`, and `rules/data-integrity.md`.
- Never silently normalize invalid data or relax assertions to make tests pass.
- Do not expand scope into unrelated refactoring or new features.

## 6. Verification and evidence
- Record exact test commands, passed/failed/skipped counts, and environment limitations using `templates/test-report.md`.
- Distinguish unit test results from runtime/MT5/DB verification.

## 7. Failure handling / escalation
- If the bug cannot be reproduced or evidence is ambiguous, stop and report what was checked and what inputs/logs are missing.
- If fixing the bug requires breaking an API/schema or changing research semantics, escalate with an ADR (`templates/decision-record.md`).

## 8. Expected output format
Use `templates/change-report.md` (and `templates/test-report.md` if detailed):
- Root cause & evidence
- Files changed & behavior changed
- Tests run & exact results
- Limitations & next step

## 9. References
- `AGENTS.md`
- `rules/engineering-principles.md`
- `rules/testing-acceptance.md`
- `rules/git-and-change-management.md`
- `templates/implementation-plan.md`
- `templates/change-report.md`
- `templates/test-report.md`
- `templates/review-checklist.md`
