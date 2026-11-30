# Skill Governance Rules

**Status: Active**
**Authority: `SKILL_ENGINEERING_STANDARD.md` (v1.0)**

- Skills are procedural instructions (Tier 5), not policy, permissions, or sources of truth.
- Skills must defer to `AGENTS.md`, `rules/`, `specs/`, and `decisions/`.
- Every skill must live at `skills/<kebab-case-name>/SKILL.md` with valid YAML frontmatter (`name`, `description`) and required sections per `SKILL_ENGINEERING_STANDARD.md` Section 3.
- Do not add empty or decorative subdirectories, or an extra `README.md` inside an individual `skills/<skill-name>/` folder.
- Every skill's lifecycle status (`Draft`, `Reviewed`, `Tested`, `Approved`, `Maintained`, `Retired`) must be tracked in `skills/README.md` and evidenced in `audit/skill-reviews/<skill-name>.md` using `templates/SKILL_REVIEW_RECORD.md`.
- Only `Approved` skills are part of the official approved skill set; `Draft`, `Reviewed`, and `Tested` skills must be clearly labeled as such.
- Never mark a skill `Tested` or `Approved` without captured evidence of security/trust review and all 5 SES test scenarios (normal, missing-input, ambiguous-trigger, rule-conflict, failure/partial-completion).
- Re-review affected skills when `AGENTS.md`, `rules/`, `specs/`, or tool/module interfaces change.
- Use `skills/skill-authoring/SKILL.md` when creating, updating, reviewing, or retiring a skill.
