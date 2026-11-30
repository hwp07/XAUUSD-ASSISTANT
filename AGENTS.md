# XAUUSD Continuous Research Assistant — Project Operating System

## Mission
Build a reliable, reproducible, evidence-driven research assistant for XAUUSDm data. It is research-only: no automated order placement, execution, or trading recommendations.

## Governance hierarchy
When documents overlap or conflict, follow this precedence order (highest to lowest):
1. **Tier 1 — Core Governance & Scope**: `AGENTS.md`, `rules/project-scope.md` (mission, research-only guardrail, scope, evidence/honesty, change protocol).
2. **Tier 2 — Durable Rules**: `rules/*.md` (engineering, data integrity, temporal integrity, research validity, testing/acceptance, git/change management, agent coordination, skill governance).
3. **Tier 3 — Specifications & Standards**: `specs/*.md`, `SKILL_ENGINEERING_STANDARD.md` (system/module contracts, data contracts, security/config, and skill engineering standard). `Draft` specs are target contracts and must be reconciled against code.
4. **Tier 4 — Architecture Decision Records**: `decisions/*.md` (recorded architectural, semantic, and scope decisions).
5. **Tier 5 — Procedural Skills**: `skills/*/SKILL.md` and `skills/README.md` (step-by-step agent workflows). Skills are procedural instructions, **not** policy, permissions, or sources of truth; they must defer to Tiers 1–4.
6. **Tier 6 — Operational State, Audits, Experiments & Templates**: `handoff/CURRENT_STATE.md`, `roadmap/ROADMAP.md`, `audit/`, `experiments/`, `templates/`.

Conflict rule: A lower tier never overrides a higher tier. If same-tier documents conflict, or if a `Draft` spec conflicts with existing code, stop, document the discrepancy, and surface it before proceeding.

## Mandatory onboarding
Before any task:
1. Read this file and `README.md`.
2. Read `handoff/CURRENT_STATE.md` and `roadmap/ROADMAP.md`.
3. Read relevant rules (`rules/`), specs (`specs/`), decisions (`decisions/`), and check `skills/README.md` for applicable procedural workflows (see `skills/onboarding/SKILL.md`).
4. Inspect the actual repository, current branch, git status, relevant files and tests.
5. Reconcile documents against code. Documents are not proof that a feature exists.
6. Report discrepancies and unknowns before making changes when they materially affect the task.

## Scope guardrails
- Primary symbol: Exness MT5 `XAUUSDm`; primary timeframes: M15, H1, H4, D1.
- No expansion to other instruments unless explicitly approved.
- No auto-trading, broker order execution, or signals intended to direct live trades.
- Avoid premature AI/ML. Prefer deterministic, testable measurement methods first.
- Do not optimize research metrics or thresholds to produce attractive results.
- Separate observations, hypotheses, validated findings, and recommendations.

## Change protocol
For non-trivial tasks:
1. Clarify the problem and inspect evidence.
2. Draft a plan with scope, risks, files, tests and acceptance criteria.
3. Wait for approval if the user has not already authorized implementation.
4. Implement the smallest coherent change.
5. Test and inspect the diff.
6. Update specs, tests, decision records, roadmap and handoff as needed.
7. Report exactly what changed, tests run/results, limitations, and next steps.

For explicit bugfix or implementation approval, proceed without repeatedly requesting approval for each small step within the approved scope. Do not expand scope.

## Evidence and honesty
Use labels: Implemented, Tested, Runtime-verified, Not verified, Proposed, Deferred.
Never claim a test passed unless it was actually executed. Never claim live MT5/database verification unless performed. Identify whether results are static review, unit test, integration test or runtime observation.

## Research integrity
- Point-in-time correctness is mandatory.
- No look-ahead, leakage, repainting without explicit disclosure, or future data in historical reconstruction.
- All research definitions must be explicit and versioned.
- Preserve raw source data and provenance where feasible.
- Event studies and conclusions must disclose sample size, selection rules, uncertainty, limitations and out-of-sample status.
- Time series evaluation must respect chronology; avoid random splitting when temporal order matters.

## Engineering
- Keep modules cohesive, readable, maintainable and beginner/team friendly.
- Prefer explicit contracts and deterministic behavior.
- Avoid speculative abstraction and unnecessary dependencies.
- Validate inputs at boundaries; fail visibly and diagnostically.
- Maintain backward compatibility unless a change is approved.
- Use migrations for schema changes; do not rely on create_all as a long-term migration system.
- Secrets, credentials and personal data must not be committed.

## Definition of done
A task is complete only when:
- Scope and acceptance criteria are met.
- Relevant tests are run and results documented.
- Diff is reviewed for unintended changes.
- Documentation/specs are updated where needed.
- No unsupported completion claims are made.
- Handoff is updated for meaningful work.

## Task boundary
If the task conflicts with these rules, specs, or the current roadmap, surface the conflict and propose resolution rather than silently overriding them.

## Skill governance
Project skills are governed by `SKILL_ENGINEERING_STANDARD.md` (v1.0) and `rules/skill-governance.md`.
- Every skill must live in `skills/<kebab-case-name>/SKILL.md` with valid metadata and required workflow/verification sections.
- Skill lifecycle state (`Draft`, `Reviewed`, `Tested`, `Approved`, `Maintained`, `Retired`) is tracked in `skills/README.md` and evidenced in `audit/skill-reviews/` using `templates/SKILL_REVIEW_RECORD.md`.
- Do not mark a skill `Tested` or `Approved` without captured evidence of the required review and 5-scenario tests.
