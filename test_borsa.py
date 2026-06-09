"""
python -m pytest test_borsa.py -v
"""
import os
import tempfile

import pandas as pd
import numpy as np
from datetime import datetime

from utils import safe_float, safe_int, clean_old_cache, compute_target_price
from signals import generate_signal
from indicators import compute_indicators
from config import VERDICT_PRIORITY, MAX_GROUP_SCORE
from notifications import check_verdict_changes
import notifications


def test_safe_float_normal():
    assert safe_float(3.14) == 3.14


def test_safe_float_nan():
    assert safe_float(float("nan")) == 0.0


def test_safe_float_none():
    assert safe_float(None, 5.0) == 5.0


def test_safe_int_normal():
    assert safe_int(42.7) == 42


def test_safe_int_nan():
    assert safe_int(float("nan")) == 0


def test_compute_target_price():
    assert compute_target_price(100.0, 90.0) == 125.0
    assert compute_target_price(100.0, 100.0) == 100.0


def make_mock_df(n=250, trend="up"):
    dates = pd.date_range(end=datetime.now(), periods=n, freq="B")
    np.random.seed(42)
    if trend == "up":
        close = 100 + np.cumsum(np.random.uniform(0.1, 0.5, n))
    elif trend == "down":
        close = 100 - np.cumsum(np.random.uniform(0.1, 0.5, n))
    else:
        close = 100 + np.cumsum(np.random.uniform(-0.3, 0.3, n))

    return pd.DataFrame(
        {
            "Open": close - np.random.uniform(0, 1, n),
            "High": close + np.random.uniform(0, 2, n),
            "Low": close - np.random.uniform(0, 2, n),
            "Close": close,
            "Volume": np.random.randint(100000, 5000000, n),
        },
        index=dates,
    )


def test_signal_uptrend():
    df = compute_indicators(make_mock_df(250, "up"))
    df["RS"] = pd.Series(1.0, index=df.index)
    sig = generate_signal(df, None, is_backtest=True)
    assert sig["score"] > 0
    assert sig["close"] > 0
    assert sig["stop_loss"] < sig["close"]
    assert sig["target"] > sig["close"]


def test_signal_downtrend():
    df = compute_indicators(make_mock_df(250, "down"))
    df["RS"] = pd.Series(1.0, index=df.index)
    sig = generate_signal(df, None, is_backtest=True)
    assert sig["score"] < 0


def test_signal_insufficient():
    df = pd.DataFrame({"Close": [100.0]})
    sig = generate_signal(df, None, False)
    assert sig["verdict"] == "Yetersiz Veri"


def test_fundamentals_cheap():
    df = compute_indicators(make_mock_df(250, "up"))
    df["RS"] = pd.Series(1.0, index=df.index)
    sig = generate_signal(df, {"valuation_status": "Çok Ucuz / İskontolu"}, False)
    assert sig["max_score"] == sum(MAX_GROUP_SCORE.values())


def test_verdict_priority():
    assert VERDICT_PRIORITY["🚀 GÜÇLÜ ALIM"] < VERDICT_PRIORITY["📈 ALIM"]
    assert VERDICT_PRIORITY["📈 ALIM"] < VERDICT_PRIORITY["⏳ BEKLE / NÖTR"]
    assert VERDICT_PRIORITY["📉 SATIM"] < VERDICT_PRIORITY["🔻 GÜÇLÜ SATIM"]


def test_indicators_columns():
    df = compute_indicators(make_mock_df(250, "up"))
    for col in ["EMA20", "EMA50", "EMA200", "MACD", "RSI", "BB_upper", "ATR", "ADX", "VWAP"]:
        assert col in df.columns


def test_verdict_changes():
    tmp = tempfile.mktemp(suffix=".json")
    old_path = notifications.ALERT_HISTORY_FILE
    notifications.ALERT_HISTORY_FILE = tmp
    try:
        r1 = [{"ticker": "THYAO.IS", "verdict": "📈 ALIM"}]
        c1 = check_verdict_changes(r1)
        assert c1 == []

        r2 = [{"ticker": "THYAO.IS", "verdict": "🚀 GÜÇLÜ ALIM"}]
        c2 = check_verdict_changes(r2)
        assert len(c2) == 1
        assert c2[0]["old_verdict"] == "📈 ALIM"
        assert c2[0]["new_verdict"] == "🚀 GÜÇLÜ ALIM"
    finally:
        notifications.ALERT_HISTORY_FILE = old_path
        if os.path.exists(tmp):
            os.remove(tmp)


if __name__ == "__main__":
    failed = []
    for name in sorted(n for n in globals() if n.startswith("test_")):
        try:
            globals()[name]()
            print(f"OK  {name}")
        except Exception as exc:
            print(f"FAIL {name}: {exc}")
            failed.append(name)
    raise SystemExit(1 if failed else 0)
