# Architecture Specification

## Target boundaries
- Source adapter: MT5 retrieval and source status.
- Data validation: schema and data invariants.
- Ingestion: deduplication, transaction behavior, persistence orchestration.
- Persistence: models, indexes, migrations.
- Data quality: gaps, freshness, integrity, health state.
- Market State Engine: explicit deterministic market structure measurements.
- Key Zone Engine: point-in-time zone generation, geometry, provenance and reaction observations.
- Research layer: event/hypothesis definitions and evaluation.
- API: external interface and request validation.
- Monitoring/reporting: health and research summaries.

## Boundary discipline
Engines consume validated data and return structured outputs. They should not silently fetch data or write unrelated side effects. Exceptions to this boundary must be documented.

## Target architecture is not implementation evidence
Use code inspection and tests to establish actual status.
