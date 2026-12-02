# Market State Engine Specification

**Status: Active baseline (B1/B2 Temporal + C1 Measurement Integrity).**

Purpose: deterministic descriptive measurements of structure, swings, volatility and price state.

## Temporal & Measurement Contract (B1/B2)
- All candle timestamps are normalized to UTC; only closed candles (`>= 30` bars) are analyzed.
- **Swing confirmation:** `left=2, right=2` confirmed swings are only eligible once `i + 2 < len(rows)`.
- **Point-in-time ATR14:** `atr14` at `data_through` uses the 14 true ranges ending at the latest bar in the `as_of` window (`trs[-14:]`).
- **Historical reconstruction (`as_of`):** `build_market_snapshot(db, symbol=..., limit=..., as_of=T)` filters `Candle.time <= T` (UTC) so future candles in the database cannot alter historical state reconstruction.
- **No implicit predictive claim:** Structural labels (`higher_highs_higher_lows`, `lower_highs_lower_lows`, `mixed`, `undetermined`) and `close_breakout_previous_20` are purely descriptive. Thresholds (`SWING_NOISE_ATR = 0.10`) remain exploratory research parameters.
- **Provenance & Edge Cases (C1):** Outputs include `definition_version` (`"market_state_v1"`) and `input_window` (`candle_count`, `first_candle_utc`, `last_candle_utc`). Zero-ATR forces `structure = "undetermined"` with a warning; zero-range candles yield `None` for range-normalized ratios.
