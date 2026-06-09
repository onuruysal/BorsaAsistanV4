"""Batch tarama ve watchlist notify"""
import os
import sys
import time
import json
import sqlite3
from datetime import datetime

from config import SCRIPT_DIR, VERDICT_PRIORITY, BATCH_DELAY_SEC, JSON_RESULTS_DIR
from utils import logger, safe_float
from data import fetch_data, compute_relative_strength
from indicators import (compute_indicators, detect_market_regime_advanced,
                        compute_weekly_trend, detect_volatility_regime,
                        compute_seasonality, compute_rrg_quadrant)
from fundamentals import get_advanced_metrics
from signals import generate_signal
from notifications import send_telegram, check_verdict_changes, load_verdict_history, save_verdict_history

# Batch modda ağır API çağrılarını atlayıp varsayılan değer kullanıyoruz
_EMPTY_ANALYST = {"target_mean": 0, "target_low": 0, "target_high": 0,
                  "recommendation": "none", "num_analysts": 0, "upside_pct": 0}
_EMPTY_INSIDER = {"net_action": "neutral", "buy_count": 0, "sell_count": 0, "net_shares": 0}
_EMPTY_FINANCIALS = {"revenue_growth": 0, "debt_to_equity": 0, "fcf": 0,
                     "fcf_positive": False, "margin_trend": "stable"}


def get_watchlist_from_db(user_id: int = 1) -> list:
    db_path = os.path.join(SCRIPT_DIR, "borsa.db")
    if not os.path.exists(db_path):
        logger.error("borsa.db bulunamadı!")
        return []
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.execute("SELECT Ticker FROM UserStocks WHERE UserID = ?", (user_id,))
        tickers = [row[0] for row in cur.fetchall()]
    finally:
        conn.close()
    return tickers


def log_batch_to_db(results: list, user_id: int):
    db_path = os.path.join(SCRIPT_DIR, "borsa.db")
    conn = sqlite3.connect(db_path)
    try:
        for r in results:
            conn.execute(
                "INSERT INTO AnalysisLog (UserID, Ticker, Price, RSI, SignalScore, Verdict) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, r["ticker"], str(r["close"]), str(r["rsi"]),
                 str(r["score"]), r["verdict"])
            )
        conn.commit()
    finally:
        conn.close()


def check_price_alerts(results: list):
    alerts = []
    for r in results:
        price = r["close"]
        sl = r.get("stop_loss", 0)
        target = r.get("target", 0)

        if sl > 0 and price <= sl:
            alerts.append(f"🚨 <b>{r['ticker']}</b> STOP kırıldı! {price:.2f} ≤ SL: {sl:.2f}")
        elif target > 0 and price >= target:
            alerts.append(f"🎯 <b>{r['ticker']}</b> TARGET ulaştı! {price:.2f} ≥ T: {target:.2f}")

    if alerts:
        send_telegram("\n".join(["⚠️ <b>Fiyat Alarmları</b>"] + alerts))


def run_batch_notify(user_id: int = 1, period: str = "1y", notify: bool = True):
    tickers = get_watchlist_from_db(user_id)
    if not tickers:
        logger.warning("Watchlist boş, taranacak hisse yok.")
        return

    logger.info(f"Batch başlıyor: {len(tickers)} hisse")
    history = load_verdict_history()
    results = []
    changes = []

    for ticker in tickers:
        try:
            df = fetch_data(ticker, period)
            if df is None or df.empty:
                logger.warning(f"{ticker}: Veri alınamadı, atlandı.")
                continue

            df = compute_indicators(df)
            df["RS"] = compute_relative_strength(df, ticker, period)

            fm = get_advanced_metrics(ticker, df, skip_yfinance=True)
            market_regime = detect_market_regime_advanced(df, period)
            weekly_trend = compute_weekly_trend(df)
            vol_regime = detect_volatility_regime(df)
            seasonality = compute_seasonality(df)

            signal = generate_signal(
                df, fm, is_backtest=False, ticker=ticker,
                market_regime=market_regime,
                weekly_trend=weekly_trend,
                analyst=_EMPTY_ANALYST,
                insider=_EMPTY_INSIDER,
                financials=_EMPTY_FINANCIALS,
                seasonality=seasonality,
                vol_regime=vol_regime,
            )

            target = signal["target"]

            result = {
                "ticker": ticker,
                "close": signal["close"],
                "verdict": signal["verdict"],
                "score": signal["score"],
                "rsi": signal["rsi"],
                "stop_loss": signal.get("stop_loss", 0),
                "target": round(target, 2),
            }
            results.append(result)

            old_verdict = history.get(ticker, "")
            new_verdict = signal["verdict"]
            if old_verdict and old_verdict != new_verdict:
                changes.append({
                    "ticker": ticker,
                    "old": old_verdict,
                    "new": new_verdict,
                    "price": signal["close"],
                })

            history[ticker] = new_verdict

        except Exception as e:
            logger.error(f"{ticker}: Hata - {e}")
            continue

    save_verdict_history(history)
    log_batch_to_db(results, user_id)

    if notify:
        if changes:
            msg = [f"🔔 <b>Sinyal Değişimi</b> ({datetime.now().strftime('%H:%M')})"]
            for c in changes:
                emoji = "📈" if "ALIM" in c["new"] else "📉" if "SATIM" in c["new"] else "⏳"
                msg.append(f"  {emoji} <b>{c['ticker']}</b>: {c['old']} → {c['new']} ({c['price']:.2f}₺)")
            send_telegram("\n".join(msg))

        check_price_alerts(results)

        buy_list = [r for r in results if "ALIM" in r["verdict"]]
        sell_list = [r for r in results if "SATIM" in r["verdict"]]
        wait_list = [r for r in results if "BEKLE" in r["verdict"]]

        msg = [f"✅ <b>Batch Tamamlandı</b> ({datetime.now().strftime('%Y-%m-%d %H:%M')})"]
        msg.append(f"📊 Toplam: {len(results)} hisse\n")

        if buy_list:
            msg.append(f"📈 <b>ALIM ({len(buy_list)}):</b>")
            for r in buy_list:
                msg.append(f"  • {r['ticker']} | {r['verdict']} | Skor: {r['score']} | {r['close']:.2f}₺")
            msg.append("")

        if sell_list:
            msg.append(f"📉 <b>SATIM ({len(sell_list)}):</b>")
            for r in sell_list:
                msg.append(f"  • {r['ticker']} | {r['verdict']} | Skor: {r['score']} | {r['close']:.2f}₺")
            msg.append("")

        if wait_list:
            msg.append(f"⏳ <b>BEKLE ({len(wait_list)}):</b>")
            for r in wait_list:
                msg.append(f"  • {r['ticker']} | {r['close']:.2f}₺")

        send_telegram("\n".join(msg))

    logger.info(f"Batch tamamlandı: {len(results)} hisse, {len(changes)} değişim")


def run_batch(tickers_csv: str, period: str):
    tickers = [t.strip().upper() for t in tickers_csv.split(",") if t.strip()]
    total = len(tickers)
    logger.info(f"BATCH MODE v4.0 — {total} hisse, period={period}")

    market_regime = {"regime": "neutral", "hurst": 0.5, "choppiness": 50,
                     "adx": 20, "atr_percentile": 50, "xu100_regime": "unknown"}
    try:
        first_df = fetch_data(tickers[0], period=period) if tickers else None
        if first_df is not None and not first_df.empty:
            first_df = compute_indicators(first_df)
            market_regime = detect_market_regime_advanced(first_df, period)
    except Exception as e:
        logger.warning(f"Market regime hesaplanamadı: {e}")

    results = []
    rrg_data = []

    for i, ticker in enumerate(tickers):
        sys.stdout.write(f"[{i+1}/{total}] {ticker}\n")
        sys.stdout.flush()

        try:
            df = fetch_data(ticker, period=period)
            if df.empty:
                raise ValueError("Veri yok")
            df = compute_indicators(df)
            df["RS"] = compute_relative_strength(df, ticker, period)

            fm = get_advanced_metrics(ticker, df, skip_yfinance=True)
            weekly_trend = compute_weekly_trend(df)
            vol_regime = detect_volatility_regime(df)
            seasonality = compute_seasonality(df)

            sig = generate_signal(
                df, fm, is_backtest=False, ticker=ticker,
                market_regime=market_regime,
                weekly_trend=weekly_trend,
                analyst=_EMPTY_ANALYST,
                insider=_EMPTY_INSIDER,
                financials=_EMPTY_FINANCIALS,
                seasonality=seasonality,
                vol_regime=vol_regime,
            )

            rrg = compute_rrg_quadrant(df, ticker, period)
            rrg_data.append({"ticker": ticker, **rrg})

            results.append({
                "ticker": ticker,
                "verdict": sig["verdict"],
                "score": sig["score"],
                "rrg_quadrant": rrg["quadrant"],
            })
            logger.info(f"  {ticker}: {sig['verdict']} [{rrg['quadrant']}]")
        except Exception as e:
            logger.error(f"  {ticker}: {e}")
            results.append({"ticker": ticker, "verdict": "ERROR", "score": 0, "rrg_quadrant": "unknown"})

        if i < total - 1:
            time.sleep(BATCH_DELAY_SEC)

    results.sort(key=lambda r: (VERDICT_PRIORITY.get(r["verdict"], 6), -r.get("score", 0)))

    output_path = os.path.join(JSON_RESULTS_DIR, "batch_result.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "period": period,
            "count": len(results),
            "market_regime": market_regime,
            "results": results,
            "rrg": rrg_data,
        }, f, indent=2, ensure_ascii=False)

    try:
        changes = check_verdict_changes(results)
        if changes:
            alerts_path = os.path.join(JSON_RESULTS_DIR, "alerts.json")
            with open(alerts_path, "w", encoding="utf-8") as f:
                json.dump({"date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "changes": changes},
                          f, indent=2, ensure_ascii=False)
            msg_lines = [f"🔔 <b>Sinyal Değişimi</b> ({datetime.now().strftime('%H:%M')})"]
            for c in changes:
                msg_lines.append(f"  ⚡ <b>{c['ticker']}</b>: {c['old_verdict']} → {c['new_verdict']}")
            send_telegram("\n".join(msg_lines))
    except Exception as e:
        logger.warning(f"Alert hatası: {e}")

    logger.info(f"Batch tamamlandı: {len(results)} hisse")
    print(f"\n✓ {len(results)} hisse → batch_result.json")