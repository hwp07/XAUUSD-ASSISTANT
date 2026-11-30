# Project Skills Registry

All project skills are governed by `SKILL_ENGINEERING_STANDARD.md` (v1.0) and `rules/skill-governance.md`.
Skills are **Tier 5 procedural instructions**: they must always defer to `AGENTS.md`, `rules/`, `specs/`, and `decisions/`.

## Lifecycle status legend
`Draft` → `Reviewed` → `Tested` → `Approved` → `Maintained` → `Retired`

> [!NOTE]
> All 10 skills below are structurally compliant with `SKILL_ENGINEERING_STANDARD.md` v1.0, but are currently labeled **`Draft`** because formal 5-scenario execution testing (SES Section 8) has not yet been executed and recorded. Per SES Section 10, they are usable as structured procedural guides but must not be claimed as `Approved` until their review records in `audit/skill-reviews/` are completed and signed off.

## Registry

| Skill | Version | Status | Primary Purpose | Review Record |
| :--- | :--- | :--- | :--- | :--- |
| `onboarding` | 1.0.0 | Draft | Onboard a new agent to repo, governance, and actual state | [onboarding.md](../audit/skill-reviews/onboarding.md) |
| `bugfix` | 1.0.0 | Draft | Evidence-based bug investigation, minimal fix, and regression test | [bugfix.md](../audit/skill-reviews/bugfix.md) |
| `feature-development` | 1.0.0 | Draft | Scope-aligned, spec-first incremental feature implementation | [feature-development.md](../audit/skill-reviews/feature-development.md) |
| `code-review` | 1.0.0 | Draft | Independent review of diff against scope, rules, and specs | [code-review.md](../audit/skill-reviews/code-review.md) |
| `data-audit` | 1.0.0 | Draft | Static and runtime audit of feed, schema, ingestion, and quality | [data-audit.md](../audit/skill-reviews/data-audit.md) |
| `temporal-audit` | 1.0.0 | Draft | Audit point-in-time validity, timestamps, pivots, ATR, and leakage | [temporal-audit.md](../audit/skill-reviews/temporal-audit.md) |
| `measurement-audit` | 1.0.0 | Draft | Audit deterministic measurement engines, provenance, and edge cases | [measurement-audit.md](../audit/skill-reviews/measurement-audit.md) |
| `research-validation` | 1.0.0 | Draft | Pre-registered, chronological, out-of-sample research validation | [research-validation.md](../audit/skill-reviews/research-validation.md) |
| `release-handoff` | 1.0.0 | Draft | Verify git/tests/docs and write accurate `CURRENT_STATE.md` handoff | [release-handoff.md](../audit/skill-reviews/release-handoff.md) |
| `skill-authoring` | 1.0.0 | Draft | Author, review, test, approve, and retire skills per SES v1.0 | [skill-authoring.md](../audit/skill-reviews/skill-authoring.md) |
