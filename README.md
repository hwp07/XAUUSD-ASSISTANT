# Project Operating System — XAUUSD Continuous Research Assistant

This is the unified governance, engineering, research, skill-standard, and handoff operating system for the **XAUUSD Continuous Research Assistant** repository (`XAUUSDm`, M15/H1/H4/D1, research-only).

## Governance hierarchy
Precedence flows from top to bottom (see `AGENTS.md` for full conflict rules):
1. **Core Governance & Scope**: `AGENTS.md`, `rules/project-scope.md`
2. **Durable Rules**: `rules/*.md` (including `rules/skill-governance.md`)
3. **Specifications & Standards**: `specs/*.md`, `SKILL_ENGINEERING_STANDARD.md`
4. **Architecture Decisions**: `decisions/*.md`
5. **Procedural Skills**: `skills/*/SKILL.md` (indexed in `skills/README.md`)
6. **Operational State, Audits, Experiments & Templates**: `handoff/CURRENT_STATE.md`, `roadmap/ROADMAP.md`, `audit/`, `experiments/`, `templates/`

## Package contents
- `AGENTS.md`: Primary agent operating protocol, hierarchy, scope guardrails, change protocol, and definition of done.
- `SKILL_ENGINEERING_STANDARD.md`: Official standard (v1.0, based on Anthropic's Agent Skills guidance) for authoring, reviewing, testing, approving, and maintaining skills.
- `rules/`: Durable engineering, data, temporal, research, testing, git, coordination, and skill governance rules.
- `specs/`: System contracts and module specifications (`Draft` or `Working baseline`).
- `roadmap/`: Dependency-ordered development phases (`roadmap/ROADMAP.md`).
- `skills/`: Reusable task workflows (`skills/README.md` lists lifecycle status and triggers).
- `templates/`: Standardized plan, task contract, test, change, decision, review, skill review, and handoff templates.
- `audit/`: Static/runtime audit snapshots (`audit-index.md`, `A0-baseline/`, `A1-data-integrity/`, `skill-reviews/`).
- `decisions/`: Architecture Decision Records (`decisions/README.md`).
- `handoff/`: Live project state and next task (`handoff/CURRENT_STATE.md`).
- `experiments/`: Research experiment protocol and registry template.

## How any AI agent should start
1. Read `AGENTS.md`, `handoff/CURRENT_STATE.md`, and `roadmap/ROADMAP.md`.
2. Inspect actual repository state (`git status`, branch, files, and tests).
3. Consult `skills/README.md` to select the right procedural workflow (`onboarding`, `bugfix`, `feature-development`, `code-review`, `data-audit`, `temporal-audit`, `measurement-audit`, `research-validation`, `release-handoff`, or `skill-authoring`).
4. Read the relevant `rules/`, `specs/`, and `decisions/` before planning or editing.

## Document status
Documents marked `Draft`, `Proposed`, `Working baseline`, or `Not verified` are not implementation facts. Code and executed tests are required to establish runtime reality.
