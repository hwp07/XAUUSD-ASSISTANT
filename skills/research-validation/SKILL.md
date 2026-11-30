---
name: research-validation
description: Design, pre-register, execute, and review hypothesis evaluations and event studies with chronological out-of-sample controls and uncertainty reporting. Activate during Phase 4 (D1/D2) or any hypothesis/experiment evaluation task.
---

# Skill: Research Validation

**Status:** Draft (pending SES v1.0 5-scenario testing)
**Version:** 1.0.0

## 1. Purpose
Ensure research hypotheses and event studies are pre-registered, chronologically valid, statistically honest, and free of data-snooping or trading-advice claims.

## 2. Trigger / activation conditions
- Creating or evaluating a hypothesis in `specs/hypothesis-system.md` or `experiments/`.
- Conducting Phase 4 (`D1`/`D2`) research validation.

## 3. Preconditions and required inputs
- Read `rules/research-validity.md`, `rules/temporal-integrity.md`, `specs/hypothesis-system.md`, `experiments/experiment-protocol.md`, and `experiments/registry-template.md`.
- Verified data-quality and temporal-integrity status for the target dataset.

## 4. Workflow
1. **Pre-register**: complete `experiments/registry-template.md` *before* inspecting outcome results (hypothesis, universe, period, eligibility, outcome, horizon, exclusions, invalidation criteria, definition/code version).
2. **Verify data & temporal readiness**: confirm data quality (`A1`/`A2`) and point-in-time validity (`B1`/`B2`) for the target window.
3. **Evaluate chronologically**: reserve an untouched out-of-sample / walk-forward period; never use random splitting on time series.
4. **Report full statistics**: sample counts, exclusions, missingness, effect sizes, distributions, uncertainty, and dependence/overlap adjustments.
5. **Run robustness checks**: sensitivity checks without optimizing thresholds to chase attractive metrics.
6. **Decision point**: if sample size is insufficient, data is compromised, or multiple-testing risk is uncontrolled, do not promote to a validated finding; document negative/ambiguous results honestly.
7. Record results, limitations, and status transition (`Supported` / `Weakened` / `Rejected`) with linked evidence.

## 5. Constraints / boundaries
- Defer to `AGENTS.md`, `rules/project-scope.md`, and `rules/research-validity.md`.
- Never treat a UI/API status like `Supported` or an observational correlation as causal proof or trading advice.
- Document negative and ambiguous results; never suppress them.

## 6. Verification and evidence
- Completed `experiments/registry-template.md` record with frozen definition version, exact data window, sample counts, and out-of-sample status.

## 7. Failure handling / escalation
- If data quality or temporal integrity is `Not verified`, stop the evaluation and block promotion until Phase 1–2 prerequisites are met.

## 8. Expected output format
Completed `experiments/registry-template.md` plus a concise research summary separating:
- Observations
- Hypotheses
- Validated findings (if any)
- Limitations & next steps

## 9. References
- `rules/research-validity.md`
- `rules/temporal-integrity.md`
- `specs/hypothesis-system.md`
- `experiments/experiment-protocol.md`
- `experiments/registry-template.md`
