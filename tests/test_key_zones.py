from datetime import datetime, timedelta
from types import SimpleNamespace
from app.services.key_zone_engine import analyze_zones

def candle(i, h, l, close=None):
    return SimpleNamespace(time=datetime(2026,1,1)+timedelta(hours=i), high=h, low=l,
                           open=l+0.3*(h-l), close=close if close is not None else l+0.5*(h-l))

def test_short_history():
    assert analyze_zones([candle(i, 102, 98) for i in range(10)],'H1')['status']=='insufficient_data'

def test_flat_feed():
    assert analyze_zones([candle(i, 100, 100, 100) for i in range(50)],'H1')['status']=='insufficient_data'

def test_pivot_cluster_and_no_strength_claim():
    rows=[]
    for i in range(100):
        high=105 if i%8==3 else 101
        low=95 if i%8==7 else 99
        rows.append(candle(i, high, low))
    result=analyze_zones(rows,'H1')
    assert result['status']=='observed'
    assert result['zones']
    assert all(z['quality']=='unrated' for z in result['zones'])
    assert all(z['lower']<z['upper'] for z in result['zones'])
