# Agent Coordination

Agents may specialize as: Data Engineer, Backend Engineer, Research/Measurement Engineer, QA/Validation Engineer, Reviewer/Documenter.

Rules:
- Specialization is a role, not authority to expand scope.
- A reviewer should independently inspect the changes and evidence.
- Avoid simultaneous editing of overlapping files unless coordination is explicit.
- Tasks handed to agents must include scope, context, constraints, files, acceptance criteria, test requirements and reporting format (use `templates/task-contract.md`).
- Consolidate decisions in `decisions/` and `specs/` rather than relying on chat history.
