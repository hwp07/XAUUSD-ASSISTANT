"""Descriptive candidate zones from confirmed swings of closed candles.

Phase 1.3.1: bounded clustering prevents single-link chaining.
No signals, strength ratings, or predictive probabilities.
"""
from datetime import datetime, timezone
from sqlalchemy import select
from app.models.entities import Candle
from app.core.config import settings
from app.services.data_health import TIMEFRAME_INTERVALS, detect_gaps
from app.services.market_state_engine import _swing_points
from app.services.mt5_feed import TIMEFRAMES

DEFINITION_VERSION = "key_zone_v1"

CLUSTER_THRESHOLD_ATR = 0.35
MAX_CLUSTER_SPAN_ATR = 0.65  # exploratory; validate against historical samples
ZONE_PADDING_ATR = 0.10
SWING_CONFIRMATION_BARS = 2
REACTION_HORIZON = 5


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _utc_iso(value: datetime | str) -> str:
    dt = datetime.fromisoformat(value) if isinstance(value, str) else value
    return _ensure_utc(dt).isoformat()


def compute_atr14_series(rows) -> list[float | None]:
    """Compute point-in-time ATR14 at each bar index using only bars <= i."""
    n = len(rows)
    if n == 0:
        return []
    trs = [0.0]
    for i in range(1, n):
        trs.append(
            max(
                rows[i].high - rows[i].low,
                abs(rows[i].high - rows[i - 1].close),
                abs(rows[i].low - rows[i - 1].close),
            )
        )
    series: list[float | None] = [None] * n
    for i in range(14, n):
        series[i] = sum(trs[i - 13 : i + 1]) / 14.0
    return series


def _bounded_clusters(points, atr=None):
    """Group sorted pivots only while *entire* cluster remains within a cap.

    Prevents chaining (A near B, B near C, but A far from C).
    When atr is None, uses each pivot's point-in-time confirm_atr.
    """
    clusters = []
    for point in sorted(points, key=lambda p: (p['price'], p['time'], p['kind'])):
        if clusters:
            last = clusters[-1]
            ref_atr = atr if atr is not None else min(last[-1]['confirm_atr'], point['confirm_atr'])
            threshold = CLUSTER_THRESHOLD_ATR * ref_atr
            max_span = MAX_CLUSTER_SPAN_ATR * ref_atr
            gap = point['price'] - last[-1]['price']
            full_span = point['price'] - last[0]['price']
            if gap <= threshold and full_span <= max_span:
                last.append(point)
                continue
        clusters.append([point])
    return clusters


def _observe_zone(rows, lower, upper, formed_index, atr):
    """Observe non-overlapping completed episodes after pivot confirmation.

    The initial approach needs a preceding bar wholly outside the zone.
    Incomplete horizons are explicitly censored, not silently discarded.
    `atr` may be a scalar float or a point-in-time ATR series indexed by bar.
    """
    is_series = isinstance(atr, (list, tuple))
    events = []
    censored = 0
    previous_side = None
    next_eligible = formed_index + 1
    for i in range(formed_index + 1, len(rows)):
        bar = rows[i]
        side = 'above' if bar.low > upper else ('below' if bar.high < lower else 'touch')
        if i < next_eligible:
            continue
        if side == 'touch' and previous_side in ('above', 'below'):
            if i + REACTION_HORIZON >= len(rows):
                censored += 1
                next_eligible = len(rows)
            else:
                bar_atr = (atr[i] or atr[formed_index]) if is_series else atr
                future = rows[i + 1:i + 1 + REACTION_HORIZON]
                if previous_side == 'above':
                    favorable = max(x.high for x in future) - upper
                    adverse = upper - min(x.low for x in future)
                else:
                    favorable = lower - min(x.low for x in future)
                    adverse = max(x.high for x in future) - lower
                events.append({'at': bar.time.isoformat(), 'approach_from': previous_side,
                               'reaction_atr': round(max(0, favorable) / bar_atr, 3),
                               'adverse_excursion_atr': round(max(0, adverse) / bar_atr, 3),
                               'horizon_bars': REACTION_HORIZON})
                next_eligible = i + REACTION_HORIZON + 1
            previous_side = None
        else:
            previous_side = None if side == 'touch' else side
    close = rows[-1].close
    position = 'above' if close > upper else ('below' if close < lower else 'inside')
    return {
        'zone_lifecycle': {'state': 'inside' if position == 'inside' else 'outside_unconfirmed',
                           'latest_close_position': position,
                           'note': 'Describes location, not a confirmed break or zone validity.'},
        'reaction_evidence': {'completed_approaches': len(events),
                              'censored_approaches': censored,
                              'non_overlapping_horizons': True,
                              'horizon_bars': REACTION_HORIZON,
                              'mean_reaction_atr': round(sum(e['reaction_atr'] for e in events) / len(events), 3) if events else None,
                              'episodes': events[-5:],
                              'note': 'Non-overlapping post-formation excursions, not predictive outcomes.'}}


def _confluence_groups(states):
    """Direct-overlap groups with a common price intersection.

    Each returned group shares an actual intersection; transitive chains
    cannot expand the displayed bounds. A zone may appear in several groups.
    """
    members = [{'timeframe': tf, 'lower': z['lower'], 'upper': z['upper'], 'center': z['center']}
               for tf, state in states.items() if state.get('status') == 'observed'
               for z in state['zones']]
    # Sweep endpoints; membership is constant within each atomic interval.
    endpoints = sorted({v for m in members for v in (m['lower'], m['upper'])})
    candidates = []
    for value in endpoints + [(a + b) / 2 for a, b in zip(endpoints, endpoints[1:])]:
        matching = frozenset(i for i, m in enumerate(members) if m['lower'] <= value <= m['upper'])
        if len({members[i]['timeframe'] for i in matching}) >= 2 and matching not in candidates:
            candidates.append(matching)
    # Remove subsets: retain maximal common-intersection membership sets.
    maximal = [c for c in candidates if not any(c < d for d in candidates)]
    result = []
    for ids in maximal:
        group = [members[i] for i in sorted(ids)]
        lower = max(m['lower'] for m in group)
        upper = min(m['upper'] for m in group)
        frames = sorted({m['timeframe'] for m in group})
        result.append({'lower': lower, 'upper': upper,
                       'timeframes': frames, 'independent_timeframe_count': len(frames),
                       'members': group,
                       'note': 'Direct common overlap; not independent predictive confirmation.'})
    return sorted(result, key=lambda g: (-g['independent_timeframe_count'], g['lower'], g['upper']))


def analyze_zones(rows, timeframe, max_zones=6):
    input_window = {
        'candle_count': len(rows),
        'first_candle_utc': _utc_iso(rows[0].time) if rows else None,
        'last_candle_utc': _utc_iso(rows[-1].time) if rows else None,
    }
    if len(rows) < 40:
        return {'timeframe': timeframe, 'status': 'insufficient_data',
                'definition_version': DEFINITION_VERSION, 'input_window': input_window,
                'zones': [], 'warnings': ['Need at least 40 closed candles']}
    atr_series = compute_atr14_series(rows)
    atr = atr_series[-1]
    if atr is None or atr <= 0:
        return {'timeframe': timeframe, 'status': 'insufficient_data',
                'definition_version': DEFINITION_VERSION, 'input_window': input_window,
                'zones': [], 'warnings': ['ATR must be positive']}
    highs, lows = _swing_points(rows)
    row_index = {_utc_iso(r.time): i for i, r in enumerate(rows)}
    raw_points = (
        [{'price': x['price'], 'time': _utc_iso(x['time']), 'kind': 'swing_high'} for x in highs]
        + [{'price': x['price'], 'time': _utc_iso(x['time']), 'kind': 'swing_low'} for x in lows]
    )
    points = []
    for p in raw_points:
        confirm_idx = row_index[p['time']] + SWING_CONFIRMATION_BARS
        if confirm_idx >= len(rows):
            continue
        confirm_atr = atr_series[confirm_idx]
        if confirm_atr is None or confirm_atr <= 0:
            continue
        points.append({**p, 'confirm_index': confirm_idx, 'confirm_atr': confirm_atr})

    clusters = _bounded_clusters(points, atr=None)
    latest = rows[-1]
    recent_times = {_utc_iso(r.time) for r in rows[-50:]}
    candidates = []
    for group in clusters:
        if len(group) < 2:
            continue
        formed_index = max(row_index[p['time']] for p in group) + SWING_CONFIRMATION_BARS
        if formed_index >= len(rows):
            continue  # never publish a zone without confirmed constituent pivots
        formation_atr = atr_series[formed_index]
        if formation_atr is None or formation_atr <= 0:
            continue
        center = sum(p['price'] for p in group) / len(group)
        lower = group[0]['price'] - ZONE_PADDING_ATR * formation_atr
        upper = group[-1]['price'] + ZONE_PADDING_ATR * formation_atr
        if latest.close > upper:
            interaction = 'close_above'
        elif latest.close < lower:
            interaction = 'close_below'
        else:
            interaction = 'inside'
        recent = sum(p['time'] in recent_times for p in group)
        observations = _observe_zone(rows, lower, upper, formed_index, atr_series)
        candidates.append({
            'lower': round(lower, 3), 'upper': round(upper, 3),
            'center': round(center, 3), 'pivot_count': len(group),
            'recent_pivot_count': recent,
            'pivot_types': sorted({p['kind'] for p in group}),
            'latest_close_interaction': interaction,
            'distance_from_latest_close_atr': round((center - latest.close) / atr, 3),
            'evidence': 'clustered_confirmed_swings',
            'quality': 'unrated', 'breakout_quality': 'not_evaluated',
            'formed_after': _utc_iso(rows[formed_index].time),
            'formation_atr14': round(formation_atr, 6),
            **observations,
        })
    candidates.sort(key=lambda z: (abs(z['distance_from_latest_close_atr']),
                                   -z['recent_pivot_count'], z['center']))
    warnings = []
    if timeframe in TIMEFRAME_INTERVALS:
        suspicious_count = sum(
            1 for g in detect_gaps([r.time for r in rows], timeframe)
            if g['gap_type'] == 'suspicious_gap'
        )
        if suspicious_count:
            warnings.append(f'{suspicious_count} suspicious_gap(s) detected in analysis window')
    return {
        'timeframe': timeframe, 'status': 'observed',
        'definition_version': DEFINITION_VERSION, 'input_window': input_window,
        'data_through': _utc_iso(latest.time), 'atr14': round(atr, 6),
        'cluster_threshold_atr': CLUSTER_THRESHOLD_ATR,
        'max_cluster_span_atr': MAX_CLUSTER_SPAN_ATR,
        'zones': candidates[:max_zones], 'total_candidate_zones': len(candidates),
        'warnings': warnings,
    }


def build_key_zone_snapshot(db, symbol=None, limit=300, max_zones=6, as_of: datetime | None = None):
    target_symbol = symbol or settings.mt5_symbol
    if target_symbol != settings.mt5_symbol:
        raise ValueError('Only the configured MT5 symbol is supported')
    if not 40 <= limit <= 2000:
        raise ValueError('limit must be between 40 and 2000')
    if not 1 <= max_zones <= 20:
        raise ValueError('max_zones must be between 1 and 20')
    ref_as_of = _ensure_utc(as_of) if as_of is not None else None
    states = {}
    for tf in TIMEFRAMES:
        stmt = select(Candle).where(
            Candle.symbol == target_symbol,
            Candle.timeframe == tf,
        )
        if ref_as_of is not None:
            stmt = stmt.where(Candle.time <= ref_as_of)
        rows = db.scalars(stmt.order_by(Candle.time.desc()).limit(limit)).all()
        states[tf] = analyze_zones(list(reversed(rows)), tf, max_zones)
    return {
        'symbol': target_symbol,
        'definition_version': DEFINITION_VERSION,
        'generated_at_utc': datetime.now(timezone.utc).isoformat(),
        'as_of_utc': ref_as_of.isoformat() if ref_as_of is not None else None,
        'mode': 'candidate_zones_with_observations', 'timeframes': states,
        'confluence_groups': _confluence_groups(states),
        'limitations': [
            'Candidate zones cluster confirmed swing pivots; they are not validated support/resistance',
            '0.35 ATR proximity, 0.65 ATR maximum pivot span, and 0.10 ATR padding are exploratory parameters',
            'Proximity and pivot counts do not imply zone strength',
            'Close-above/below describes current location, not a fresh breakout event',
            'Reaction excursions use post-formation candles and are not predictive validation',
            'Confluence groups require a direct common price intersection and use returned zones only',
            'Reaction horizons do not overlap; incomplete approaches are censored',
            'Lifecycle labels describe close location, not confirmed breakout or zone failure',
            'No retest requirement, breakout follow-through or predictive probability is inferred',
            'No trade recommendation or execution',
        ],
    }

