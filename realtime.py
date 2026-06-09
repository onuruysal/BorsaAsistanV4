"""Real-time fiyat izleme + Stop/Target alarm"""
import os
import time
import json
import schedule
import yfinance as yf
from datetime import datetime

from config import SCRIPT_DIR, JSON_RESULTS_DIR
from utils import logger
from notifications import send_telegram
from batch import get_watchlist_from_db


ALERTS_FILE = os.path.join(JSON_RESULTS_DIR,  "active_alerts.json")



def load_active_alerts() -> dict:
    """Aktif stop/target alarmları yükle"""
    if os.path.exists(ALERTS_FILE):
        try:
            with open(ALERTS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def save_active_alerts(alerts: dict):
    with open(ALERTS_FILE, "w", encoding="utf-8") as f:
        json.dump(alerts, f, indent=2, ensure_ascii=False)


def register_alert(ticker: str, stop_loss: float, target: float):
    """Yeni alarm kaydet (analiz sonrası otomatik çağrılır)"""
    alerts = load_active_alerts()
    alerts[ticker] = {
        "stop_loss": stop_loss,
        "target": target,
        "registered": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "triggered": False,
    }
    save_active_alerts(alerts)


def check_prices():
    """Tüm aktif alarmları kontrol et"""
    alerts = load_active_alerts()
    if not alerts:
        return

    triggered = []

    for ticker, alert in alerts.items():
        if alert.get("triggered"):
            continue

        try:
            t = yf.Ticker(ticker)
            price = t.fast_info.get("lastPrice", 0)
            if price <= 0:
                continue

            sl = alert["stop_loss"]
            target = alert["target"]

            if sl > 0 and price <= sl:
                triggered.append(f"🚨 <b>{ticker}</b> STOP LOSS! {price:.2f}₺ ≤ SL:{sl:.2f}₺")
                alert["triggered"] = True
                alert["trigger_type"] = "stop_loss"
                alert["trigger_price"] = price
                alert["trigger_date"] = datetime.now().strftime("%Y-%m-%d %H:%M")

            elif target > 0 and price >= target:
                triggered.append(f"🎯 <b>{ticker}</b> TARGET! {price:.2f}₺ ≥ T:{target:.2f}₺")
                alert["triggered"] = True
                alert["trigger_type"] = "target"
                alert["trigger_price"] = price
                alert["trigger_date"] = datetime.now().strftime("%Y-%m-%d %H:%M")

        except Exception as e:
            logger.warning(f"Fiyat alınamadı {ticker}: {e}")

    if triggered:
        send_telegram("\n".join(["⚠️ <b>FİYAT ALARMI</b>\n"] + triggered))
        save_active_alerts(alerts)
        logger.info(f"Alarm tetiklendi: {len(triggered)} hisse")


def check_big_moves():
    """Watchlist'te %3+ hareket var mı?"""
    tickers = get_watchlist_from_db()
    moves = []

    for ticker in tickers:
        try:
            t = yf.Ticker(ticker)
            price = t.fast_info.get("lastPrice", 0)
            prev = t.fast_info.get("previousClose", 0)

            if prev <= 0 or price <= 0:
                continue

            change_pct = ((price - prev) / prev) * 100

            if change_pct >= 4.0:
                moves.append(f"🚀 <b>{ticker}</b> +%{change_pct:.1f} ({price:.2f}₺)")
            elif change_pct <= -4.0:
                moves.append(f"🔻 <b>{ticker}</b> %{change_pct:.1f} ({price:.2f}₺)")

        except Exception:
            continue

        time.sleep(0.5)  # Rate limit

    if moves:
        send_telegram("\n".join(["📊 <b>Büyük Hareketler</b>\n"] + moves))


def run_monitor(interval_min: int = 15):
    """Ana polling döngüsü"""
    print(f"⚡ Real-time Monitor aktif ({interval_min} dk aralık)")
    print(f"   Saat: 09:30 - 18:15 arası çalışır")
    print(f"   Ctrl+C ile durdur\n")

    # Her X dakikada stop/target kontrol
    schedule.every(interval_min).minutes.do(check_prices)

    # Her 30 dakikada büyük hareket kontrol
    schedule.every(30).minutes.do(check_big_moves)

    # Başlangıç kontrolü
    check_prices()

    while True:
        now = datetime.now()
        hour = now.hour
        weekday = now.weekday()  # 0=Pazartesi, 6=Pazar

        # Sadece borsa saatlerinde çalış (Pazartesi-Cuma, 09:30-18:15)
        if weekday < 5 and 9 <= hour <= 18:
            schedule.run_pending()
        elif weekday >= 5:
            pass  # Hafta sonu bekle

        time.sleep(30)


if __name__ == "__main__":
    run_monitor(interval_min=15)