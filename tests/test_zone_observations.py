from datetime import datetime, timedelta
from types import SimpleNamespace
from app.services.key_zone_engine import _observe_zone, _confluence_groups


def bar(i, high, low, close):
    return SimpleNamespace(time=datetime(2026, 1, 1) + timedelta(hours=i),
                           high=high, low=low, close=close)


def test_reaction_ignores_preformation_and_incomplete_episodes():
    rows = [bar(i, 103, 102, 102.5) for i in range(20)]
    rows[2] = bar(2, 100, 99, 99.5)  # touch before formation
    rows[9] = bar(9, 100, 99, 99.5)  # completed after formation
    rows[18] = bar(18, 100, 99, 99.5)  # horizon incomplete
    result = _observe_zone(rows, 99, 101, 5, 2)
    assert result['reaction_evidence']['completed_approaches'] == 1
    assert result['reaction_evidence']['episodes'][0]['at'] == rows[9].time.isoformat()


def test_confluence_deduplicates_timeframes():
    states = {'H1': {'status':'observed','zones':[
        {'lower':100,'upper':105,'center':102},
        {'lower':104,'upper':108,'center':106}]},
        'H4': {'status':'observed','zones':[
        {'lower':103,'upper':106,'center':104}]}}
    groups = _confluence_groups(states)
    assert len(groups) == 1
    assert groups[0]['independent_timeframe_count'] == 2
    assert len(groups[0]['members']) == 3


def test_no_confluence_without_cross_timeframe_overlap():
    states = {'H1': {'status':'observed','zones':[{'lower':100,'upper':105,'center':102}]},
              'H4': {'status':'observed','zones':[{'lower':106,'upper':110,'center':108}]}}
    assert _confluence_groups(states) == []
