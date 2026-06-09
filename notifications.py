"""Telegram bildirim ve verdict history"""
import os
import json

from config import SCRIPT_DIR, JSON_RESULTS_DIR
from utils import logger

TELEGRAM_CONFIG_FILE = os.path.join(SCRIPT_DIR, "telegram_config.json")
ALERT_HISTORY_FILE = os.path.join(JSON_RESULTS_DIR, "verdict_history.json")


def load_telegram_config():
    if not os.path.exists(TELEGRAM_CONFIG_FILE):
        return None
    try:
        with open(TELEGRAM_CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        if cfg.get("enabled") and cfg.get("bot_token") and cfg.get("chat_id"):
            return cfg
    except Exception:
        pass
    return None


def send_telegram(message: str):
    cfg = load_telegram_config()
    if not cfg:
        return
    try:
        import urllib.request
        url = f"https://api.telegram.org/bot{cfg['bot_token']}/sendMessage"
        data = json.dumps({
            "chat_id": cfg["chat_id"],
            "text": message,
            "parse_mode": "HTML",
        }).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=10)
        logger.info("Telegram bildirim gönderildi.")
    except Exception as e:
        logger.warning(f"Telegram gönderilemedi: {e}")


def load_verdict_history() -> dict:
    if os.path.exists(ALERT_HISTORY_FILE):
        try:
            with open(ALERT_HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def save_verdict_history(history: dict):
    with open(ALERT_HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def check_verdict_changes(results: list) -> list:
    history = load_verdict_history()
    changes = []
    new_history = {}
    for r in results:
        ticker = r["ticker"]
        verdict = r["verdict"]
        new_history[ticker] = verdict
        if ticker in history and history[ticker] != verdict:
            changes.append({
                "ticker": ticker,
                "old_verdict": history[ticker],
                "new_verdict": verdict,
            })
    save_verdict_history(new_history)
    return changes