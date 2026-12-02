# Data Contract

**Status: Active baseline (A1.1 Candle Validation + A2 Gap & Freshness Diagnostics).**

## 1. Candle record schema
Every candle ingested for `XAUUSDm` (`M15`, `H1`, `H4`, `D1`) must define:
- `symbol`: non-empty string matching configured `settings.mt5_symbol` (`XAUUSDm` by default).
- `timeframe`: one of `M15`, `H1`, `H4`, `D1`.
- `time`: timezone-aware `datetime` normalized to UTC (`timezone.utc`).
- `open`, `high`, `low`, `close`: finite floats (`math.isfinite`), strictly positive (`> 0`).
- `tick_volume`: integer `>= 0` (Exness MT5 tick volume is a source-specific activity proxy; `0` is permitted on quiet bars).
- `source`: non-empty string (e.g., `"MT5"`).

## 2. Validation invariants (A1.1)
1. **Required fields present:** `symbol`, `timeframe`, `time`, `open`, `high`, `low`, `close`, `tick_volume`, `source`.
2. **Identity match:** `symbol` matches expected symbol; `timeframe` matches expected timeframe and is in `("M15", "H1", "H4", "D1")`.
3. **Finite numeric values:** `open`, `high`, `low`, `close` are real numbers (not `bool`, `NaN`, `inf`, `-inf`) and `> 0`.
4. **OHLC relationships:** `low <= high`, `low <= open <= high`, `low <= close <= high`.
5. **Volume invariant:** `tick_volume` is an integer (not `bool`) and `>= 0`.
6. **Timestamp invariant:** `time` is a timezone-aware `datetime` (converted to UTC if another tzinfo is attached; naive datetimes are rejected).
7. **Batch deduplication:** No duplicate key `(symbol, timeframe, time)` within a single ingestion batch; the first occurrence is kept and subsequent duplicates are rejected with reason `duplicate_in_batch`.
8. **Closed candle policy:** `mt5_feed.fetch_closed_candles` fetches from position `1` (excluding the still-forming bar at position `0`).

## 3. Rejection & error policy
- **Never silently normalize invalid values into acceptable ones** (e.g., never clamp `high`/`low` or replace `NaN` with `0`).
- Invalid rows are rejected with structured diagnostic records (`index`, `reason`, `field`, `time`) and excluded from persistence.
- Batch status classification:
  - `ok`: `fetched > 0` and `rejected == 0`
  - `empty`: `fetched == 0`
  - `partial_invalid`: `accepted > 0` and `rejected > 0`
  - `all_invalid`: `fetched > 0` and `accepted == 0`

## 4. Gap Detection & Classification (A2)
Consecutive persisted candles `(prev_time, curr_time)` for `(symbol, timeframe)` sorted ascending in UTC are evaluated against the expected timeframe interval (`M15=15m`, `H1=60m`, `H4=240m`, `D1=1440m`):
- **Contiguous:** `curr_time - prev_time == interval` → no gap.
- **Session gap (`session_gap`):**
  - `weekend_close`:
    - Intraday (`M15`, `H1`, `H4`): `prev_time` on Friday (`>= 20:00 UTC`), `curr_time` on Sunday (`>= 21:00 UTC`) or Monday (`<= 01:00 UTC`), and total delta `<= 52 hours`.
    - Daily (`D1`): `prev_time` on Friday, `curr_time` on Sunday or Monday, and total delta `<= 72 hours`.
  - `daily_rollover`:
    - `M15` or `H1` only: `prev_time` in `20:00..22:59 UTC`, `curr_time` in `21:00..23:59 UTC`, and `interval < delta <= 2 hours`.
- **Suspicious gap (`suspicious_gap`):**
  - `missing_bars`: any other `delta > interval` (e.g., mid-session outage or unscheduled holiday).
  - `sub_interval_step`: `delta < interval` (misaligned timestamps).

## 5. Per-Timeframe Freshness & Source Health (A2)
Given an explicit UTC reference timestamp `as_of`:
- `data_through`: latest persisted candle `time` in UTC (`None` if `candle_count == 0`).
- `age_seconds`: `(as_of - data_through).total_seconds()` when `data_through` is present.
- `max_stale_seconds`: `2 * interval` (`M15=1800s`, `H1=7200s`, `H4=28800s`, `D1=172800s`).
- `freshness_status`:
  - `empty`: `candle_count == 0`.
  - `fresh`: `0 <= age_seconds <= max_stale_seconds`.
  - `stale`: `age_seconds > max_stale_seconds` or `age_seconds < 0`.
- Read-only diagnostics are exposed via `GET /health/data` for all supported timeframes (`M15`, `H1`, `H4`, `D1`).
