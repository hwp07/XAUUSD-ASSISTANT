---
name: code-review
description: Perform an independent, read-only code review of a diff, PR, or module against project scope, architecture boundaries, data/temporal integrity, and test evidence. Activate when reviewing changes before approval or handoff.
---

# Skill: Independent Code Review

**Status:** Draft (pending SES v1.0 5-scenario testing)
**Version:** 1.0.0

## 1. Purpose
Provide an objective, evidence-backed review of code or documentation changes to catch scope drift, temporal leakage, silent data corruption, and missing tests.

## 2. Trigger / activation conditions
- User or coordinating agent requests a code review of a change, branch, or file set.
- Before finalizing a bugfix or feature handoff.

## 3. Preconditions and required inputs
- Target diff, file list, or commit range.
- Relevant `task-contract.md` / `implementation-plan.md`, `rules/`, and `specs/`.

## 4. Workflow
1. Read the task scope, acceptance criteria, and relevant `rules/` and `specs/`.
2. Inspect `git status` and `git diff` (or the target files) line by line.
3. Evaluate against `templates/review-checklist.md`:
   - Scope adherence (no unrelated edits or scope expansion)
   - Boundary validation & explicit failure behavior
   - Data integrity & temporal/point-in-time correctness (no look-ahead)
   - Security & secrets handling (`specs/security-and-config.md`)
   - Test coverage (normal, boundary, invalid, failure, regression) and actual test execution evidence
   - Documentation, ADR, and handoff updates
4. **Decision point**: if tests were not run or evidence is missing, flag it explicitly; do not infer runtime pass from static reading.
5. Compile findings ordered by severity (`Critical`, `High`, `Medium`, `Low`) with exact file/line references, evidence, impact, and remediation.

## 5. Constraints / boundaries
- **Do not rewrite or edit application code during review** unless explicitly instructed to switch to implementation.
- Defer to `AGENTS.md` Evidence and Honesty: never report unexecuted checks as passing.

## 6. Verification and evidence
- Reference exact file paths, line numbers, symbols, and observed command outputs.
- Clearly distinguish `Static review` findings from `Executed test` results.

## 7. Failure handling / escalation
- If the diff is incomplete, base commit is unclear, or acceptance criteria are missing, stop and request clarification before issuing an approval.

## 8. Expected output format
- Review verdict (`Approve`, `Approve with minor notes`, or `Changes requested`)
- Completed `templates/review-checklist.md`
- Numbered findings (`Severity | File:Line | Evidence | Impact | Remediation`)

## 9. References
- `AGENTS.md`
- `rules/agent-coordination.md`
- `rules/git-and-change-management.md`
- `rules/testing-acceptance.md`
- `specs/security-and-config.md`
- `templates/review-checklist.md`
