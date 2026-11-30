---
name: release-handoff
description: Verify git diff/status, executed tests, config/secrets safety, and documentation consistency, and update handoff/CURRENT_STATE.md before ending a task or session. Activate at the end of any meaningful task or milestone.
---

# Skill: Release and Handoff

**Status:** Draft (pending SES v1.0 5-scenario testing)
**Version:** 1.0.0

## 1. Purpose
Leave the repository in a clean, verifiable, self-contained state so the next AI agent or engineer can resume accurately without relying on chat history.

## 2. Trigger / activation conditions
- Completion of a bugfix, feature, audit, or governance update.
- Pause or handoff of work to another agent or future session.

## 3. Preconditions and required inputs
- Summary of work performed, files touched, and commands executed.
- Access to `git status`, `git diff`, `handoff/CURRENT_STATE.md`, and `templates/handoff-report.md`.

## 4. Workflow
1. Inspect `git status` and `git diff` to verify only intended files were modified and no secrets, credentials, or stray artifacts are included.
2. Verify all claimed tests were actually executed after the final edit; record exact commands and pass/fail/skip counts.
3. Verify affected `specs/`, `rules/`, `decisions/`, `roadmap/ROADMAP.md`, and `audit/` are updated and internally consistent.
4. **Decision point**: if any check was not run or failed, record it explicitly as `Not verified` or `Failed` — never omit or smooth over failures.
5. Update `handoff/CURRENT_STATE.md` with verified branch/commit, current baseline, changes made, known issues/unknowns, and the concrete next task.
6. Produce the final handoff summary using `templates/handoff-report.md`.

## 5. Constraints / boundaries
- Defer to `AGENTS.md` (Definition of done, Evidence and honesty) and `rules/git-and-change-management.md`.
- Never commit or include secrets, `.env` values, credentials, or personal data in handoff reports.

## 6. Verification and evidence
- Exact `git status` / branch / commit state.
- Exact test commands and observed output after final edits.

## 7. Failure handling / escalation
- If uncommitted/untracked pre-existing changes or failing tests remain at handoff, document them clearly in `Known issues` and `Next task` rather than discarding user work.

## 8. Expected output format
Completed `handoff/CURRENT_STATE.md` and a concise final report following `templates/handoff-report.md`.

## 9. References
- `AGENTS.md`
- `rules/git-and-change-management.md`
- `rules/testing-acceptance.md`
- `handoff/CURRENT_STATE.md`
- `templates/handoff-report.md`
