# Engineering Principles

1. Boundary validation: validate source data and external inputs.
2. Single responsibility: keep feed, ingestion, persistence, validation, engines, API and reporting distinct.
3. Explicit contracts: define schemas, invariants, states and failure behavior.
4. Reproducibility: configuration, definitions, code version and data lineage should make outputs repeatable.
5. Small changes: avoid broad rewrites when a focused change suffices.
6. Observability: errors and degraded states must be visible, classified and actionable.
7. Safe failure: corrupt/unknown inputs should not silently become research evidence.
8. Compatibility: preserve APIs/data behavior or document and test breaking changes.
9. Dependency discipline: justify new dependencies; lock versions where appropriate.
10. No undocumented assumptions: record important design decisions.
