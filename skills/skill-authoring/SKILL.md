---
name: skill-authoring
description: Create, update, review, test, approve, or retire a project skill under SKILL_ENGINEERING_STANDARD.md (v1.0). Activate when adding a new skill, upgrading an existing SKILL.md, conducting a skill review, or retiring an obsolete skill.
---

# Skill: Skill Authoring and Lifecycle Management

**Status:** Draft (pending SES v1.0 5-scenario testing)
**Version:** 1.0.0

## 1. Purpose
Operationalize `SKILL_ENGINEERING_STANDARD.md` (v1.0) so every project skill is concise, composable, governance-aligned, security-reviewed, and tested before approval.

## 2. Trigger / activation conditions
- Request to create a new skill in `skills/<skill-name>/`.
- Request to update, review, test, approve, or retire an existing skill.
- Governance/rule/spec changes that invalidate an existing skill's workflow.

## 3. Preconditions and required inputs
- Read `SKILL_ENGINEERING_STANDARD.md`, `rules/skill-governance.md`, `skills/README.md`, and `templates/SKILL_REVIEW_RECORD.md`.
- Clear problem statement, owner, and narrow activation trigger that does not duplicate an existing skill.

## 4. Workflow
1. **Check necessity and overlap**: inspect `skills/README.md` to confirm no existing skill already covers the workflow.
2. **Design structure**: create `skills/<kebab-case-name>/SKILL.md` (add `references/`, `scripts/`, or `assets/` only if genuinely needed; never add empty dirs or an extra `README.md` inside the skill folder).
3. **Author `SKILL.md`**: include YAML frontmatter (`name`, `description` with capability + trigger) and the 9 required SES body sections (Purpose, Trigger, Preconditions, Workflow, Constraints, Verification, Failure handling, Output format, References).
4. **Security and trust review**: inspect any scripts, dependencies, external URLs, or reference files per SES Section 6 (no untrusted execution, no secret leakage, no governance conflicts).
5. **Run 5-scenario SES testing** (in a clean/controlled environment):
   - Normal task
   - Missing-input task
   - Ambiguous trigger
   - Conflict with governing rule (`AGENTS.md` / `rules/`)
   - Failure or partial-completion task
6. **Decision point**: only promote status to `Approved` if all checklist items in SES Section 7 and all 5 test scenarios pass with captured evidence. Otherwise keep status as `Draft`, `Reviewed`, or `Tested` and record gaps.
7. **Record evidence and update registry**: complete `audit/skill-reviews/<skill-name>.md` using `templates/SKILL_REVIEW_RECORD.md` and update `skills/README.md`.

## 5. Constraints / boundaries
- Defer to `AGENTS.md`, `rules/skill-governance.md`, and `SKILL_ENGINEERING_STANDARD.md`.
- Do not execute untrusted scripts during review.
- Never claim a skill is `Tested` or `Approved` without captured test evidence.

## 6. Verification and evidence
- Verify YAML frontmatter, section completeness, valid internal file links, and recorded 5-scenario test evidence in `audit/skill-reviews/<skill-name>.md`.

## 7. Failure handling / escalation
- If a skill conflicts with `AGENTS.md`, `rules/`, or `specs/`, revise the skill (Tier 5) to defer to the higher tier; never weaken Tier 1–4 governance to fit a skill.
- If a skill is redundant or unsafe, mark it `Retired` in `skills/README.md` and its review record.

## 8. Expected output format
- Updated/created `skills/<skill-name>/SKILL.md`
- Completed `audit/skill-reviews/<skill-name>.md`
- Updated `skills/README.md` entry

## 9. References
- `SKILL_ENGINEERING_STANDARD.md`
- `rules/skill-governance.md`
- `skills/README.md`
- `templates/SKILL_REVIEW_RECORD.md`
- `audit/audit-index.md`
