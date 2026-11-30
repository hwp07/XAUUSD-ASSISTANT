# System Specification

**Status: Working baseline; reconcile against repository.**

## Purpose
A research assistant that collects, validates, stores and analyzes XAUUSDm market data, generates reproducible descriptive observations and supports disciplined research.

## Instrument/timeframes
Primary instrument: Exness MT5 `XAUUSDm`.
Primary timeframes: M15, H1, H4, D1.

## Expected high-level flow
MT5 adapter → validation → ingestion/persistence → quality/freshness monitoring → deterministic measurement engines → research/event layer → API/reporting → optional Telegram delivery.

This flow is target architecture and may not be fully implemented.

## Non-functional goals
Correctness, point-in-time validity, reproducibility, traceability, diagnosability, maintainability, testability and transparent limitations.

## Research-only limitation
The system must not place trades or present findings as individualized trading directives.
