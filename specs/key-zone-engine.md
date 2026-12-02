# Key Zone Engine Specification

**Status: Active baseline (B1/B2 Temporal + C2 Measurement Integrity).**

## Temporal & Point-in-Time Semantics (B1/B2)
- All candle timestamps are normalized to UTC.
- **Pivot confirmation:** A swing high/low at bar `i` (using `left=2, right=2`) is not known until bar `formed_index = i + 2` closes. Pivots with `formed_index >= len(rows)` are never published.
- **Point-in-time ATR14:** At any bar `i >= 14`, `atr14[i]` is the simple mean of the 14 true ranges ending at bar `i` (`trs[i-13 : i+1]`). Endpoint `atr14[-1]` must never be applied retrospectively to earlier zone formation or historical reaction episodes.
- **Zone formation & bounds:** A cluster's `formed_index` is `max(pivot_index) + 2`, with `formed_after = rows[formed_index].time`. Zone padding (`±0.10 * atr14[formed_index]`) uses the point-in-time ATR at `formed_index`.
- **Reaction observations:** Post-formation approaches (`formed_index + 1 .. len(rows) - 1`) are non-overlapping (`REACTION_HORIZON = 5`), incomplete horizons are explicitly `censored`, and each episode's `reaction_atr` / `adverse_excursion_atr` is normalized by `atr14[touch_index]`.
- **Historical reconstruction (`as_of`):** `build_key_zone_snapshot(db, ..., as_of=T)` filters `Candle.time <= T` (UTC) so no candle after `T` can influence zones or observations.
- **Confluence:** Direct common price intersection across `>= 2` timeframes; no transitive chaining; no predictive score or confidence claim.
- **Provenance (C2):** Outputs include `definition_version` (`"key_zone_v1"`) and `input_window` (`candle_count`, `first_candle_utc`, `last_candle_utc`) with UTC-normalized timestamps.
