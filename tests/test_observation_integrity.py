"""Phase 1.3.2.1 integrity regression tests."""
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from app.services import key_zone_engine as engine


def candle(i, high=110, low=109):
    return SimpleNamespace(time=datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(hours=i),
                           high=high, low=low, close=(high + low) / 2, open=low)


def test_transitive_confluence_does_not_expand_into_chain():
    states = {'D1': {'status': 'observed', 'zones': [{'lower': 100, 'upper': 110, 'center': 105}]},
              'H4': {'status': 'observed', 'zones': [{'lower': 108, 'upper': 118, 'center': 113}]},
              'H1': {'status': 'observed', 'zones': [{'lower': 116, 'upper': 126, 'center': 121}]}}
    groups = engine._confluence_groups(states)
    assert len(groups) == 2
    assert [(g['lower'], g['upper']) for g in groups] == [(108, 110), (116, 118)]
    assert all(g['independent_timeframe_count'] == 2 for g in groups)


def test_reaction_horizons_are_nonoverlapping_and_incomplete_counted():
    rows = [candle(i) for i in range(25)]
    for i in (4, 8, 12, 23):
        rows[i] = candle(i, 101, 99)
    # Outside at 3,7,11,22; touches 4,8,12,23.
    result = engine._observe_zone(rows, 99, 101, 0, 10)['reaction_evidence']
    assert [e['at'] for e in result['episodes']] == [rows[4].time.isoformat(), rows[12].time.isoformat()]
    assert result['censored_approaches'] == 1
    assert result['non_overlapping_horizons'] is True


def test_formation_timestamp_is_actual_confirmation_candle(monkeypatch):
    rows = [candle(i, high=110 + (i % 3), low=109 + (i % 3)) for i in range(45)]
    def pivots(_rows):
        return ([{'time': rows[40].time.isoformat(), 'price': 111},
                 {'time': rows[41].time.isoformat(), 'price': 111.2}], [])
    monkeypatch.setattr(engine, '_swing_points', pivots)
    result = engine.analyze_zones(rows, 'H1')
    assert result['zones'][0]['formed_after'] == rows[43].time.isoformat()


def test_unconfirmed_pivot_cluster_is_not_published(monkeypatch):
    rows = [candle(i, high=110 + (i % 3), low=109 + (i % 3)) for i in range(45)]
    def pivots(_rows):
        return ([{'time': rows[42].time.isoformat(), 'price': 111},
                 {'time': rows[44].time.isoformat(), 'price': 111.2}], [])
    monkeypatch.setattr(engine, '_swing_points', pivots)
    result = engine.analyze_zones(rows, 'H1')
    assert result['zones'] == []
