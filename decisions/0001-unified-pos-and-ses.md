# ADR — Unify Project Operating System v1 and Skill Engineering Standard v1.0

- ID: ADR-0001
- Date: 2026-11-30
- Status: Accepted

## Context
The repository contained two separate governance documents/packs:
1. Project Operating System v1 (`AGENTS.md`, `README.md`, `rules/`, `specs/`, `roadmap/`, `skills/`, `templates/`, `audit/`, `decisions/`, `handoff/`, `experiments/`).
2. Skill Engineering Standard v1.0 (`SKILL_ENGINEERING_STANDARD.md`, `templates/SKILL_REVIEW_RECORD.md`).

Static inspection revealed three structural gaps:
- No explicit precedence hierarchy between governance, rules, specs, decisions, and skills.
- Existing `skills/*/SKILL.md` files lacked YAML frontmatter, required SES v1.0 sections, and review records, conflicting with SES Section 10 ("Only Approved skills may be placed in the official skill set. Draft and tested-but-unapproved skills must be clearly labeled").
- `handoff/CURRENT_STATE.md` contained stale ZIP-era assumptions (`app.zip`, "tests absent") that conflicted with the actual repository (`app/` and `tests/` with 22 passing pytest tests).

## Decision
1. Establish a 6-tier Governance Hierarchy in `AGENTS.md` (Tier 1 Core Governance & Scope → Tier 2 Durable Rules → Tier 3 Specifications & Standards → Tier 4 ADRs → Tier 5 Procedural Skills → Tier 6 Operational State/Audits/Experiments/Templates).
2. Keep `SKILL_ENGINEERING_STANDARD.md` v1.0 at repository root as a Tier 3 standard, backed by `rules/skill-governance.md` (Tier 2), `skills/README.md` (registry), `skills/skill-authoring/SKILL.md`, and `audit/skill-reviews/<skill-name>.md` (Tier 6 evidence).
3. Upgrade all 9 existing skills and add `skill-authoring` to conform structurally to SES v1.0, while honestly labeling all 10 skills as `Draft` in `skills/README.md` and `audit/skill-reviews/` until 5-scenario execution testing (SES Section 8) is completed and recorded.
4. Reconcile `handoff/CURRENT_STATE.md` against observed repository state without modifying any application source code (`app/` or `tests/`).

## Alternatives
- **Move `SKILL_ENGINEERING_STANDARD.md` into `specs/`**: Rejected to preserve existing file path compatibility and avoid breaking external references.
- **Mark upgraded skills as `Approved` immediately**: Rejected because `AGENTS.md` ("Evidence and honesty") and SES Section 8/10 forbid claiming `Tested` or `Approved` without captured 5-scenario test evidence.

## Consequences and risks
- New AI agents have a single, conflict-free onboarding and execution path.
- Existing skills remain usable as `Draft` procedural guides, with clear visibility into the remaining SES 5-scenario test requirement.
- Any future rule or spec change must trigger re-review of affected skills per `rules/skill-governance.md`.

## Evidence
- Static inspection of all POS v1 and SES v1.0 files on 2026-11-30.
- `python -m pytest -q`: 22 passed in 1.16s (baseline verification, no app code modified).

## Revisit conditions
- When all 10 skills complete 5-scenario SES testing and are promoted to `Approved`.
- If the repository adopts an external skill packaging or distribution format.
