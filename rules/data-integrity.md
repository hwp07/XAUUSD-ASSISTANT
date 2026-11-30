# Data Integrity Rules

- Store the instrument identity and source metadata with data.
- Define candle semantics: OHLC, volume type, timeframe, timestamp timezone, closure status.
- Reject or quarantine malformed rows; never silently normalize invalid values into acceptable ones.
- Validate finite values, OHLC relationships, duplicate keys, ordering, timestamps, and volume constraints.
- Distinguish legitimate market/session gaps from suspicious gaps.
- Track per-timeframe freshness, last successful retrieval, failures and data-through timestamp.
- Repeated ingestion must not create duplicates or corrupt existing rows.
- Data repairs must be auditable and preferably preserve original source evidence.
- Define behavior for empty responses, source errors, partial responses and database errors.
- Treat tick volume as source-specific activity proxy, not exchange-wide traded volume.
