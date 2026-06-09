"""
SuperBorsaBot — Telegram komut dinleyici
Kullanım: python telegram_bot.py
"""

import json
import os
import time
import urllib.request
import logging

from data import fetch_data
from indicators import compute_indicators
from signals import generate_signal
from batch import run_batch_notify

logger = logging.getLogger("TelegramBot")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(SCRIPT_DIR, "telegram_config.json")


def load_config():
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


cfg = load_config()
BOT_TOKEN = cfg["bot_token"]
API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"


def send_message(chat_id, text):
    data = json.dumps({"chat_id": chat_id, "text": text, "parse_mode": "HTML"}).encode("utf-8")
    req = urllib.request.Request(
        f"{API_URL}/sendMessage",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    urllib.request.urlopen(req, timeout=10)


def analyze(ticker: str) -> str:
    """Hisse analiz et, sonucu metin olarak döndür."""
    ticker = ticker.upper().strip()
    if not ticker.endswith(".IS"):
        ticker += ".IS"

    try:
        df = fetch_data(ticker, "1y")
        if df is None or df.empty:
            return f"❌ {ticker}: Veri alınamadı."

        df = compute_indicators(df)
        signal = generate_signal(df, None, is_backtest=False, ticker=ticker)

        close = signal["close"]
        verdict = signal["verdict"]
        score = signal["score"]
        max_score = signal["max_score"]
        rsi = signal["rsi"]
        sl = signal.get("stop_loss", 0)
        target = signal.get("target", 0)

        emoji = "📈" if "ALIM" in verdict else "📉" if "SATIM" in verdict else "⏳"

        msg = (
            f"{emoji} <b>{ticker}</b>\n"
            f"━━━━━━━━━━━━━━━\n"
            f"💰 Fiyat: <b>{close:.2f}₺</b>\n"
            f"📊 Sinyal: <b>{verdict}</b>\n"
            f"⚡ Skor: <b>{score}/{max_score}</b>\n"
            f"📉 RSI: {rsi:.1f}\n"
        )
        if sl > 0:
            msg += f"🛑 Stop Loss: {sl:.2f}₺\n"
        if target > 0:
            upside = ((target - close) / close) * 100
            msg += f"🎯 Target: {target:.2f}₺ ({upside:+.1f}%)\n"

        return msg

    except Exception as e:
        return f"❌ {ticker}: Hata - {e}"


def handle_message(message: dict):
    """Gelen mesajı işle."""
    chat_id = message["chat"]["id"]
    text = message.get("text", "").strip()

    if not text:
        return

    if text == "/start":
        send_message(
            chat_id,
            "🤖 <b>SuperBorsaBot</b> aktif!\n\nKullanım:\n• Hisse kodu yaz: <code>THYAO</code>\n• /scan — Watchlist tarama",
        )
        return

    if text == "/help":
        send_message(
            chat_id,
            "📖 <b>Komutlar:</b>\n"
            "• <code>THYAO</code> — Tek hisse analiz\n"
            "• <code>THYAO SISE EREGL</code> — Çoklu analiz\n"
            "• /scan — Watchlist batch\n"
            "• /alerts — Aktif alarmlar\n"
            "• /clear — Tetiklenen alarmları temizle\n"
            "• /help — Yardım",
        )
        return

    if text == "/scan":
        send_message(chat_id, "⏳ Watchlist taranıyor...")
        run_batch_notify(user_id=1, period="1y", notify=True)
        return

    if text == "/alerts":
        from realtime import load_active_alerts

        alerts = load_active_alerts()
        active = {k: v for k, v in alerts.items() if not v.get("triggered")}
        if active:
            msg = ["📋 <b>Aktif Alarmlar:</b>\n"]
            for ticker, a in active.items():
                msg.append(f"  • <b>{ticker}</b> | SL: {a['stop_loss']:.2f} | T: {a['target']:.2f}")
            send_message(chat_id, "\n".join(msg))
        else:
            send_message(chat_id, "ℹ️ Aktif alarm yok.")
        return

    if text == "/clear":
        from realtime import load_active_alerts, save_active_alerts

        alerts = load_active_alerts()
        cleaned = {k: v for k, v in alerts.items() if not v.get("triggered")}
        removed = len(alerts) - len(cleaned)
        save_active_alerts(cleaned)
        send_message(chat_id, f"✅ {removed} tetiklenmiş alarm temizlendi.")
        return

    tickers = text.replace(",", " ").split()
    for t in tickers:
        if t.startswith("/"):
            continue
        send_message(chat_id, analyze(t))


def poll():
    """Long polling ile mesajları dinle."""
    logger.info("SuperBorsaBot dinliyor...")
    offset = 0

    while True:
        try:
            url = f"{API_URL}/getUpdates?offset={offset}&timeout=30"
            req = urllib.request.Request(url)
            resp = urllib.request.urlopen(req, timeout=35)
            data = json.loads(resp.read().decode("utf-8"))

            for update in data.get("result", []):
                offset = update["update_id"] + 1
                if "message" in update:
                    handle_message(update["message"])

        except KeyboardInterrupt:
            logger.info("Bot durduruluyor...")
            break
        except Exception as e:
            logger.error(f"Polling hatası: {e}")
            time.sleep(5)


if __name__ == "__main__":
    poll()
