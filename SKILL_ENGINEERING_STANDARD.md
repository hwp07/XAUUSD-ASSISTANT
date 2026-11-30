# Skill Engineering Standard (SES)
Version: 1.0
Status: Approved baseline
POS Tier: Tier 3 — Specification & Standard (see `AGENTS.md` and `rules/skill-governance.md`)
Reference: Anthropic's Agent Skills repository and official authoring guidance
This standard defines how project-specific agent skills are designed, reviewed, tested, versioned, and maintained. It uses Anthropic's skill patterns as a reference, not as an authority overriding project governance.

## 0. Project Operating System integration
- Enforceable summary rule: `rules/skill-governance.md` (Tier 2).
- Skill registry and lifecycle status: `skills/README.md`.
- Authoring workflow: `skills/skill-authoring/SKILL.md`.
- Review evidence template and records: `templates/SKILL_REVIEW_RECORD.md` and `audit/skill-reviews/<skill-name>.md`.

## 1. Governing principles
- Skills are procedural instructions, not policy, permissions, or sources of truth.
- Skills must defer to project specifications, AGENTS.md, security policy, and human approval boundaries.
- Each skill must have one primary purpose and an explicit activation scope.
- Prefer concise instructions and progressive disclosure: metadata, core workflow, supporting references/scripts/assets.
- Skills must be composable, avoid duplication, and must not assume exclusive activation.
- Skills must be tested against real tasks, edge cases, and failure scenarios before approval.
- Avoid claiming checks passed unless evidence is captured.

## 2. Required directory structure
A minimal skill:
skill-name/
  SKILL.md

Optional files only where useful:
  references/  supporting documents loaded as needed
  scripts/     deterministic utilities, with safe usage documented
  assets/      templates or resources used by the skill

Do not add empty or decorative directories. Do not place an additional README inside the skill folder unless the distribution format explicitly requires it.

## 3. SKILL.md requirements
YAML frontmatter:
---
name: kebab-case-name
description: Concise description of what it does and when it should be activated.
---

The body must contain, as applicable:
1. Purpose
2. Trigger / activation conditions
3. Preconditions and required inputs
4. Workflow: ordered, actionable steps
5. Constraints / boundaries
6. Verification and evidence
7. Failure handling / escalation
8. Expected output format
9. References to supporting files

## 4. Metadata quality
- Name: lowercase letters, numbers, hyphens; descriptive; avoid vague names.
- Description: states both capability and trigger; not merely a topic label.
- Trigger conditions must be narrow enough to reduce accidental activation.
- Avoid unsupported platform-specific claims; declare compatibility when relevant.

## 5. Workflow quality
- Use numbered steps and explicit decision points.
- Identify required input, expected intermediate state, and output.
- Separate actions from verification.
- Include stop conditions when evidence is missing, permissions are unclear, or the task conflicts with governing documents.
- Keep SKILL.md focused; move large references to references/.
- Prefer deterministic scripts over lengthy prose when appropriate, but review scripts for safety and explain their behavior.

## 6. Security and trust review
Before approval, inspect all scripts and external references. Check for:
- network calls, credential access, secret handling, destructive operations
- shell commands and file deletion/mutation scope
- dependencies and license
- prompt-injection or instruction-conflict risks in references
- data exposure, logging, and privacy risks
Do not execute untrusted scripts during review. Use a sandbox for test execution.

## 7. Skill admission checklist
- [ ] Problem and owner are identified
- [ ] Trigger is specific
- [ ] Skill does not duplicate existing instructions without justification
- [ ] Instructions are compatible with project governance
- [ ] Required inputs and output are defined
- [ ] Workflow is actionable and bounded
- [ ] Verification steps are testable
- [ ] Failure and escalation behavior are specified
- [ ] Supporting files are necessary and referenced
- [ ] Scripts/dependencies/references are reviewed
- [ ] License/provenance recorded
- [ ] Test cases cover normal, edge, and conflict conditions
- [ ] Reviewer approves
- [ ] Version and change history recorded

## 8. Testing
Test each skill in a clean or controlled environment using:
- Normal task
- Missing-input task
- Ambiguous trigger
- Conflict with governing rule
- Failure or partial-completion task
Evaluate whether the agent activated correctly, followed steps, respected boundaries, produced the expected output, and supplied evidence. Record failures and revise.

## 9. Versioning and maintenance
- Assign semantic versioning where practical (MAJOR: breaking workflow changes; MINOR: new capability; PATCH: correction).
- Record source provenance, review date, and owner.
- Pin reviewed external material to a commit or release when copying/adapting it.
- Re-review when project rules, tool interfaces, dependencies, or skill workflow change.
- Retire skills that are unused, redundant, or unsafe.

## 10. Approval states
Draft -> Reviewed -> Tested -> Approved -> Maintained -> Retired.
Only Approved skills may be placed in the official skill set. Draft and tested-but-unapproved skills must be clearly labeled.

## 11. Evidence record
For each approved skill, maintain a review record containing: name, version, purpose, trigger, source/provenance, reviewer, test scenarios, test results, unresolved issues, approval date, and next review date.

## 12. Reference sources
- https://github.com/anthropics/skills
- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview
- https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
