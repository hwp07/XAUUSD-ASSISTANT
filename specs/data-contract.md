# Data Contract — Draft

A candle record should define at minimum:
- symbol and source
- timeframe
- timestamp and timezone convention
- open, high, low, close
- volume field and volume semantics
- retrieval metadata where practical

## Validation draft
1. Required fields present.
2. Numeric values finite.
3. OHLC values positive for this instrument (confirm source/contract before enforcement).
4. `low <= open <= high`, `low <= close <= high`, `low <= high`.
5. Volume is nonnegative unless source semantics explicitly permit otherwise.
6. Timestamp valid and aligned to timeframe/source convention.
7. No duplicate key `(symbol, timeframe, timestamp)`.
8. Ordering and gap diagnostics.
9. Closed candle policy explicit.
10. Source failures/empty/partial responses classified.

These are draft criteria. Do not implement controversial source-specific checks without confirming semantics and test fixtures.
