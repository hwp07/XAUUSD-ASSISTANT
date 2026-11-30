---
name: onboarding
description: Onboard to the XAUUSD Continuous Research Assistant repository, reconcile governance documents against actual code and tests, and identify the next safe task. Activate at the start of any new session, task, or agent handoff before planning or editing.
---

# Skill: Project Onboarding

**Status:** Draft (pending SES v1.0 5-scenario testing)
**Version:** 1.0.0

## 1. Purpose
Ensure a new AI agent understands project scope, governance hierarchy, actual repository state, and discrepancies between documentation and code before making any changes.

## 2. Trigger / activation conditions
- Start of a new conversation or session in this repository.
- Handing off work to a new agent.
- Before scoping a bugfix, feature, or audit when repo state has not yet been verified in the current session.

## 3. Preconditions and required inputs
- Read access to `AGENTS.md`, `README.md`, `handoff/CURRENT_STATE.md`, `roadmap/ROADMAP.md`, and `skills/README.md`.
- Shell/read access to inspect `git status`, branches, files, and tests.

## 4. Workflow
1. Read `AGENTS.md` (especially Governance Hierarchy, Scope Guardrails, Change Protocol, Evidence and Honesty) and `README.md`.
2. Read `handoff/CURRENT_STATE.md` and `roadmap/ROADMAP.md` to identify the claimed baseline and next task.
3. Inspect actual repository state (`git status`, `git branch -a`, `git log -n 5` if commits exist, and directory layout).
4. Read task-relevant rules (`rules/`), specs (`specs/`), decisions (`decisions/`), and audits (`audit/`).
5. **Reconcile docs against code**: verify whether claimed modules, patches, migrations, or tests actually exist.
6. Run the existing test suite (if safe and non-destructive) to establish a current test baseline.
7. **Decision point**: If material discrepancies, missing dependencies, or scope conflicts are found, stop and report them before proposing or executing changes.
8. Summarize verified state, discrepancies, next task, and risks, and request approval if the user has not yet authorized implementation.

## 5. Constraints / boundaries
- Defer to `AGENTS.md` and `rules/project-scope.md` at all times.
- Do **not** modify source code, databases, or governance files during onboarding.
- Never treat `Draft` specs, roadmap items, or prior chat claims as proof of implementation.

## 6. Verification and evidence
- Capture exact `git status` / branch output and exact test commands + pass/fail/skip counts.
- Label all findings using `Implemented`, `Tested`, `Runtime-verified`, `Not verified`, `Proposed`, or `Deferred`.

## 7. Failure handling / escalation
- If `handoff/CURRENT_STATE.md` is missing or contradicts the repo, document the exact discrepancy and use code/test evidence as the factual baseline.
- If tests cannot run (missing environment/DB/MT5), record the exact error and mark runtime verification as `Not verified`.

## 8. Expected output format
Concise onboarding summary covering:
- Repo/branch/git state
- Verified test baseline (command + counts)
- Document-vs-code discrepancies and unknowns
- Recommended next task and approval status

## 9. References
- `AGENTS.md`
- `README.md`
- `handoff/CURRENT_STATE.md`
- `roadmap/ROADMAP.md`
- `rules/git-and-change-management.md`
- `skills/README.md`
