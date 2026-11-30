# Market State Engine Specification

**Status: Draft; reconcile actual implementation.**

Purpose: deterministic descriptive measurements of structure, swings, volatility and price state.

Requirements:
- Define pivot/swing logic and confirmation.
- Document ATR inputs and point-in-time calculation.
- Define structure classification rules and ambiguity states.
- Ensure output provenance: input window, timestamp, definitions/version.
- No implicit predictive claim.
- Tests cover pivot confirmation, edge cases, missing bars and temporal validity.
- Thresholds are research parameters, not validated constants, until tested.
