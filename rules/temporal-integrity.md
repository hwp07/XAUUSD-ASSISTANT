# Temporal Integrity Rules

- All timestamps have explicit timezone semantics; normalize storage and calculations consistently.
- Separate pivot origin, confirmation time, zone formation time, observation time, data-through time and outcome window where applicable.
- At historical time T, calculations may only use data available by T.
- ATR and other dynamic normalization factors must be calculated point-in-time, not from the present endpoint applied retrospectively.
- Future observations may not alter the record of what the system knew at past T; if retrospective recomputation is performed, version it and label it.
- Confirmed pivots cannot be treated as known before confirmation.
- Event windows must not overlap unintentionally or double-count outcomes.
- Every historical simulation/reconstruction must document availability assumptions.
