"""Probabilistic Engine — Outcome Database"""
import os
import json
from datetime import datetime, timedelta

import yfinance as yf

from config import SCRIPT_DIR, JSON_RESULTS_DIR

OUTCOME_DB_FILE = os.path.join(JSON_RESULTS_DIR, "outcome_db.json")
OUTCOME_HORIZON_DAYS = 30


def load_outcome_db() -> dict:
    if os.path.exists(OUTCOME_DB_FILE):
        try:
            with open(OUTCOME_DB_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"trades": [], "stats": {}}


def save_outcome_db(db: dict):
    with open(OUTCOME_DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=2, ensure_ascii=False)


def log_signal_to_outcome_db(ticker: str, score: int, verdict: str,
                              regime: str, close: float, target: float, stop_loss: float):
    db = load_outcome_db()
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "ticker": ticker,
        "score": score,
        "verdict": verdict,
        "regime": regime,
        "entry_price": round(close, 2),
        "target": round(target, 2),
        "stop_loss": round(stop_loss, 2),
        "outcome": None,
        "exit_price": None,
        "exit_date": None,
    }
    db["trades"].append(entry)
    if len(db["trades"]) > 5000:
        db["trades"] = db["trades"][-5000:]
    save_outcome_db(db)


def _normalize_ohlc(df):
    if df.empty:
        return df
    df = df.copy()
    df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
    return df


def _resolve_trade_from_history(trade: dict) -> bool:
    """
    Girişten sonra günlük OHLC ile SL/hedef dokunuşunu kontrol et.
    Aynı günde ikisi de dokunursa önce stop (muhafazakâr) sayılır.
  """
    try:
        entry_date = datetime.strptime(trade["date"], "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return False

    today = datetime.now().date()
    days_elapsed = (today - entry_date).days
    if days_elapsed < 1:
        return False

    horizon_end = entry_date + timedelta(days=OUTCOME_HORIZON_DAYS)
    fetch_end = min(today, horizon_end) + timedelta(days=1)

    target = float(trade.get("target") or 0)
    stop = float(trade.get("stop_loss") or 0)

    try:
        hist = yf.download(
            trade["ticker"],
            start=entry_date.isoformat(),
            end=fetch_end.isoformat(),
            auto_adjust=True,
            progress=False,
        )
        hist = _normalize_ohlc(hist)
        if hist.empty:
            if days_elapsed >= OUTCOME_HORIZON_DAYS:
                trade["outcome"] = "unknown"
                trade["exit_date"] = horizon_end.isoformat()
                return True
            return False

        for idx, row in hist.iterrows():
            bar_date = idx.date() if hasattr(idx, "date") else entry_date
            if bar_date < entry_date:
                continue

            low = float(row["Low"])
            high = float(row["High"])

            if stop > 0 and low <= stop:
                trade["outcome"] = "loss"
                trade["exit_price"] = round(stop, 2)
                trade["exit_date"] = bar_date.isoformat()
                return True

            if target > 0 and high >= target:
                trade["outcome"] = "win"
                trade["exit_price"] = round(target, 2)
                trade["exit_date"] = bar_date.isoformat()
                return True

        if days_elapsed >= OUTCOME_HORIZON_DAYS:
            last_close = float(hist["Close"].iloc[-1])
            trade["outcome"] = "timeout"
            trade["exit_price"] = round(last_close, 2)
            trade["exit_date"] = min(today, horizon_end).isoformat()
            return True

    except Exception:
        if days_elapsed >= OUTCOME_HORIZON_DAYS:
            trade["outcome"] = "unknown"
            trade["exit_date"] = horizon_end.isoformat()
            return True

    return False


def update_outcome_db():
    db = load_outcome_db()
    updated = False
    for trade in db["trades"]:
        if trade.get("outcome") is not None:
            continue
        if _resolve_trade_from_history(trade):
            updated = True

    if updated:
        completed = [t for t in db["trades"] if t["outcome"] in ("win", "loss", "timeout")]
        wins = [t for t in completed if t["outcome"] == "win"]
        losses = [t for t in completed if t["outcome"] == "loss"]
        total = len(completed)
        db["stats"] = {
            "total_signals": total,
            "wins": len(wins),
            "losses": len(losses),
            "win_rate": round(len(wins) / total * 100, 1) if total > 0 else 0,
            "last_updated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        save_outcome_db(db)


def get_probability_for_setup(score: int, regime: str) -> dict:
    db = load_outcome_db()
    completed = [t for t in db["trades"] if t["outcome"] in ("win", "loss")]
    if len(completed) < 10:
        return {"sample_size": len(completed), "win_rate": 0, "enough_data": False}

    similar = [t for t in completed
               if abs(t.get("score", 0) - score) <= 3
               and t.get("regime", "") == regime]

    if len(similar) < 5:
        similar = [t for t in completed if abs(t.get("score", 0) - score) <= 5]

    if len(similar) < 5:
        return {"sample_size": len(similar), "win_rate": 0, "enough_data": False}

    wins = len([t for t in similar if t["outcome"] == "win"])
    wr = wins / len(similar) * 100

    return {"sample_size": len(similar), "win_rate": round(wr, 1), "enough_data": True}
