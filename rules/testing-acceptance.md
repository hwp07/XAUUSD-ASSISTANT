# Testing and Acceptance

Test layers: unit, integration, database, source-adapter/runtime, regression and research reproducibility.

For each change, identify tests from risk and scope. Tests should cover normal cases, boundary cases, invalid inputs, failures and regression risks.

Acceptance evidence:
- exact commands executed;
- results and counts;
- tests skipped and reason;
- environment/source limitations;
- diff review.

A green unit suite does not imply live MT5 validation. A static audit does not imply runtime correctness.

Record test results using `templates/test-report.md` (or `templates/SKILL_REVIEW_RECORD.md` for skill validation).
