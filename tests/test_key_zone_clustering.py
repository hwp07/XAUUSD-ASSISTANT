"""Phase 1.3.1 regression tests; no database or MT5 required."""
from datetime import datetime, timedelta
from types import SimpleNamespace
from app.services.key_zone_engine import (
    _bounded_clusters, analyze_zones, MAX_CLUSTER_SPAN_ATR, ZONE_PADDING_ATR,
)


def _point(price, index):
    return {'price': price, 'time': str(index), 'kind': 'swing_high'}


def test_chain_does_not_create_giant_zone():
    # Adjacent pivots within 0.35 ATR, endpoints > 0.65 ATR apart.
    points = [_point(price, i) for i, price in enumerate([100, 103, 106, 109, 112])]
    clusters = _bounded_clusters(points, atr=10)
    assert [len(group) for group in clusters] == [3, 2]
    assert all(group[-1]['price'] - group[0]['price'] <= MAX_CLUSTER_SPAN_ATR * 10
               for group in clusters)


def test_nearby_pivots_still_cluster():
    clusters = _bounded_clusters([_point(100, 0), _point(102, 1)], atr=10)
    assert len(clusters) == 1
    assert len(clusters[0]) == 2


def test_result_width_is_bounded_for_synthetic_candles():
    start = datetime(2026, 1, 1)
    rows = []
    for i in range(80):
        mid = 100 + (i % 12) * 0.5
        rows.append(SimpleNamespace(time=start + timedelta(hours=i),
                                    open=mid, high=mid + 1,
                                    low=mid - 1, close=mid + 0.2))
    result = analyze_zones(rows, 'H1', max_zones=20)
    assert result['status'] == 'observed'
    atr = result['atr14']
    for zone in result['zones']:
        assert zone['upper'] - zone['lower'] <= (MAX_CLUSTER_SPAN_ATR + 2 * ZONE_PADDING_ATR) * atr + 0.003
        assert zone['quality'] == 'unrated'
        assert zone['breakout_quality'] == 'not_evaluated'
