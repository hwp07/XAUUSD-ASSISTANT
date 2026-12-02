"""Read-only market observations from confirmed closed candles; never trading signals."""
from datetime import datetime, timezone
from statistics import median
from sqlalchemy import select
from app.models.entities import Candle
from app.core.config import settings
from app.services.data_health import TIMEFRAME_INTERVALS, detect_gaps
from app.services.mt5_feed import TIMEFRAMES

DEFINITION_VERSION = "market_state_v1"
SWING_NOISE_ATR = 0.10  # Descriptive threshold; calibrate against historical examples.


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _swing_points(rows, left=2, right=2):
    highs, lows = [], []
    for i in range(left, len(rows)-right):
        window = rows[i-left:i+right+1]
        if all(rows[i].high > x.high for j,x in enumerate(window) if j != left):
            highs.append({"time":_ensure_utc(rows[i].time).isoformat(),"price":rows[i].high})
        if all(rows[i].low < x.low for j,x in enumerate(window) if j != left):
            lows.append({"time":_ensure_utc(rows[i].time).isoformat(),"price":rows[i].low})
    return highs, lows

def _compare(a, b, tolerance):
    difference = b-a
    if difference > tolerance: return "higher"
    if difference < -tolerance: return "lower"
    return "equal_within_noise"

def _alignment(states):
    directional = {tf:s["structure"] for tf,s in states.items() if s.get("status")=="observed" and s.get("structure") in ("higher_highs_higher_lows","lower_highs_lower_lows")}
    mixed = [tf for tf,s in states.items() if s.get("structure")=="mixed"]
    unknown = [tf for tf,s in states.items() if s.get("structure") in ("undetermined",None) or s.get("status")!="observed"]
    if len(directional)==len(TIMEFRAMES) and len(set(directional.values()))==1:
        label="aligned"
    elif len(set(directional.values()))>1:
        label="conflicting"
    elif len(directional)>=2:
        label="partial"
    else:
        label="insufficient_evidence"
    return {"structure_alignment":label,"directional_timeframes":directional,"mixed_timeframes":mixed,"undetermined_timeframes":unknown,
            "note":"Alignment describes structural labels, not forecast certainty."}

def analyze_candles(rows, timeframe):
    n=len(rows)
    input_window={
        "candle_count":n,
        "first_candle_utc":_ensure_utc(rows[0].time).isoformat() if n else None,
        "last_candle_utc":_ensure_utc(rows[-1].time).isoformat() if n else None,
    }
    result={"timeframe":timeframe,"candles":n,"status":"insufficient_data","definition_version":DEFINITION_VERSION,"input_window":input_window,"warnings":[]}
    if n<30:
        result["warnings"].append("Need at least 30 closed candles")
        return result
    ranges=[max(r.high-r.low,0) for r in rows]
    trs=[max(rows[i].high-rows[i].low,abs(rows[i].high-rows[i-1].close),abs(rows[i].low-rows[i-1].close)) for i in range(1,n)]
    atr=sum(trs[-14:])/14
    median_range=median(ranges[-21:-1]); last=rows[-1]
    highs,lows=_swing_points(rows); highs=highs[-2:]; lows=lows[-2:]
    tolerance=atr*SWING_NOISE_ATR
    structure="undetermined"; swing_comparison={"highs":None,"lows":None,"tolerance_atr":round(tolerance,6)}
    if len(highs)==2 and len(lows)==2:
        hc=_compare(highs[0]["price"],highs[1]["price"],tolerance)
        lc=_compare(lows[0]["price"],lows[1]["price"],tolerance)
        swing_comparison.update({"highs":hc,"lows":lc})
        if hc=="higher" and lc=="higher": structure="higher_highs_higher_lows"
        elif hc=="lower" and lc=="lower": structure="lower_highs_lower_lows"
        elif "equal_within_noise" in (hc,lc): structure="undetermined"
        else: structure="mixed"
    rng=last.high-last.low; body=abs(last.close-last.open)
    direction="up" if last.close>last.open else "down" if last.close<last.open else "flat"
    prev_high=max(r.high for r in rows[-21:-1]); prev_low=min(r.low for r in rows[-21:-1])
    breakout="above_previous_20_high" if last.close>prev_high else "below_previous_20_low" if last.close<prev_low else "none"
    close_location=(last.close-last.low)/rng if rng>0 else None
    # Previous bars are already closed. A fresh breakout has no future follow-through evidence yet.
    breakout_metrics={"observation":breakout,"previous_high":prev_high,"previous_low":prev_low,
        "close_distance_atr":round((last.close-prev_high)/atr,4) if breakout=="above_previous_20_high" and atr>0 else round((prev_low-last.close)/atr,4) if breakout=="below_previous_20_low" and atr>0 else None,
        "body_to_range":round(body/rng,4) if rng>0 else None,
        "close_location_in_range":round(close_location,4) if close_location is not None else None,
        "range_to_atr":round(rng/atr,4) if atr>0 else None,
        "follow_through":"not_yet_observed" if breakout!="none" else "not_applicable"}
    if atr<=0:
        structure="undetermined"
        result["warnings"].append("ATR is zero; inspect price feed")
    if timeframe in TIMEFRAME_INTERVALS:
        suspicious_count=sum(1 for g in detect_gaps([r.time for r in rows],timeframe) if g["gap_type"]=="suspicious_gap")
        if suspicious_count:
            result["warnings"].append(f"{suspicious_count} suspicious_gap(s) detected in analysis window")
    result.update({"status":"observed","data_through":_ensure_utc(last.time).isoformat(),"structure":structure,
        "confirmed_swings":{"highs":highs,"lows":lows},"swing_comparison":swing_comparison,
        "volatility":{"atr14":round(atr,6),"median_range_previous_20":round(median_range,6)},
        "last_candle":{"direction":direction,"body_to_range":round(body/rng,4) if rng>0 else None,
            "range_to_previous_median":round(rng/median_range,3) if median_range>0 else None,
            "close_location_in_range":round(close_location,4) if close_location is not None else None,
            "range_to_atr":round(rng/atr,4) if atr>0 else None},
        "close_breakout_previous_20":breakout_metrics})
    return result

def build_market_snapshot(db, symbol=None, limit=300, as_of: datetime | None = None):
    symbol=symbol or settings.mt5_symbol
    if symbol!=settings.mt5_symbol: raise ValueError("Only the configured MT5 symbol is supported")
    if not 30<=limit<=2000: raise ValueError("limit must be between 30 and 2000")
    ref_as_of = _ensure_utc(as_of) if as_of is not None else None
    states={}
    for tf in TIMEFRAMES:
        stmt = select(Candle).where(Candle.symbol==symbol,Candle.timeframe==tf)
        if ref_as_of is not None:
            stmt = stmt.where(Candle.time<=ref_as_of)
        rows=db.scalars(stmt.order_by(Candle.time.desc()).limit(limit)).all()
        states[tf]=analyze_candles(list(reversed(rows)),tf)
    return {"symbol":symbol,"definition_version":DEFINITION_VERSION,"generated_at_utc":datetime.now(timezone.utc).isoformat(),
        "as_of_utc": ref_as_of.isoformat() if ref_as_of is not None else None,
        "mode":"observations_only",
        "timeframes":states,"cross_timeframe":_alignment(states),
        "limitations":["Swing pivots require two right-side closed candles", "Swing noise tolerance is 0.10 ATR and not empirically calibrated",
            "Previous-20 breakout is not a validated key zone", "Breakout follow-through requires later closed candles and is not yet assessed",
            "No trade recommendation or predictive probability is produced"]}
