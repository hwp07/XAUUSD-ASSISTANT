"""Read-only MT5 data adapter. No order execution functions are imported or called."""
from datetime import datetime, timezone
from app.core.config import settings

TIMEFRAMES = ("M15", "H1", "H4", "D1")

def fetch_closed_candles(timeframe: str, count: int = 300) -> list[dict]:
    if timeframe not in TIMEFRAMES:
        raise ValueError(f"Unsupported timeframe: {timeframe}")
    if not 1 <= count <= 5000:
        raise ValueError("count must be between 1 and 5000")
    try:
        import MetaTrader5 as mt5
    except ImportError as exc:
        raise RuntimeError("MetaTrader5 requires a supported Windows Python environment") from exc
    options = {}
    if settings.mt5_path:
        options["path"] = settings.mt5_path
    if settings.mt5_login is not None:
        if not settings.mt5_password or not settings.mt5_server:
            raise RuntimeError("MT5_PASSWORD and MT5_SERVER are required when MT5_LOGIN is set")
        options.update(login=settings.mt5_login, password=settings.mt5_password, server=settings.mt5_server)
    if not mt5.initialize(**options):
        raise RuntimeError(f"MT5 initialization failed: {mt5.last_error()}")
    try:
        if not mt5.symbol_select(settings.mt5_symbol, True):
            raise RuntimeError(f"Cannot select MT5 symbol {settings.mt5_symbol}: {mt5.last_error()}")
        tf = getattr(mt5, f"TIMEFRAME_{timeframe}")
        # Position 0 is the still-forming candle; exclude it to prevent lookahead.
        rates = mt5.copy_rates_from_pos(settings.mt5_symbol, tf, 1, count)
        if rates is None:
            raise RuntimeError(f"MT5 rates request failed: {mt5.last_error()}")
        return [{"symbol": settings.mt5_symbol, "timeframe": timeframe,
                 "time": datetime.fromtimestamp(int(r["time"]), tz=timezone.utc),
                 "open": float(r["open"]), "high": float(r["high"]),
                 "low": float(r["low"]), "close": float(r["close"]),
                 "tick_volume": int(r["tick_volume"]), "source": "MT5"}
                for r in rates]
    finally:
        mt5.shutdown()
