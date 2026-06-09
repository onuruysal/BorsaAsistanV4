"""Full analiz ve Live mode"""
import os
import sys
import json
from datetime import datetime

from config import SCRIPT_DIR, JSON_RESULTS_DIR
from utils import logger, safe_float
from data import fetch_data, compute_relative_strength
from indicators import (compute_indicators, detect_market_regime_advanced,
                        compute_weekly_trend, detect_volatility_regime,
                        compute_seasonality, compute_squeeze, compute_rrg_quadrant,
                        compute_kelly)
from fundamentals import (get_advanced_metrics, get_analyst_consensus,
                          get_insider_activity, get_financial_health)
from signals import generate_signal
from backtest import run_backtest
from chart import plot_analysis
from outcome import log_signal_to_outcome_db, get_probability_for_setup


def run_live(ticker: str, period: str):
    logger.info(f"LIVE MODE — {ticker}")
    df = fetch_data(ticker, period=period)
    if df.empty:
        return None
    df = compute_indicators(df)
    df["RS"] = compute_relative_strength(df, ticker, period)

    f_metrics = get_advanced_metrics(ticker, df)
    market_regime = detect_market_regime_advanced(df, period)
    weekly_trend = compute_weekly_trend(df)
    vol_regime = detect_volatility_regime(df)
    seasonality = compute_seasonality(df)
    analyst = get_analyst_consensus(ticker)
    insider = get_insider_activity(ticker)
    financials = get_financial_health(ticker)

    signal = generate_signal(
        df, f_metrics, is_backtest=False, ticker=ticker,
        market_regime=market_regime,
        weekly_trend=weekly_trend,
        analyst=analyst,
        insider=insider,
        financials=financials,
        seasonality=seasonality,
        vol_regime=vol_regime,
    )

    target = signal["target"]
    conf = min(abs(signal["score"]) / signal["max_score"] * 100, 100)

    print(f"\n{'═'*50}")
    print(f"  ⚡ LIVE — {ticker}: {signal['verdict']} (Skor: {signal['score']:+d}, Güven: %{conf:.0f})")
    print(f"  💰 {signal['close']:.2f} | 🛑 SL:{signal['stop_loss']:.2f} | 🎯 T:{target:.2f}")
    print(f"  📊 Rejim: {market_regime['regime'].upper()} | Hurst: {market_regime['hurst']:.3f}")
    print(f"{'═'*50}\n")

    json_path = os.path.join(JSON_RESULTS_DIR, f"{ticker}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "ticker": ticker,
            "period": period,
            "mode": "live_v4",
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "signal": {
                "score": signal["score"],
                "max_score": signal["max_score"],
                "verdict": signal["verdict"],
                "close": round(signal["close"], 2),
                "stop_loss": round(signal["stop_loss"], 2),
                "target": round(target, 2),
                "rsi": round(signal["rsi"], 2),
                "z_score": round(signal["z_score"], 2),
                "adx": round(safe_float(df["ADX"].iloc[-1]), 1),
                "confidence": round(conf, 1),
            },
            "metrics": {
                k: (round(v, 4) if isinstance(v, float) else v)
                for k, v in f_metrics.items()
            },
            "regime": market_regime,
            "backtest": {"total_return": 0, "total_trades": 0, "win_rate": 0, "max_drawdown": 0},
            "details": [
                {"name": n, "desc": d, "points": p}
                for n, d, _, p in signal["details"]
            ],
        }, f, indent=2, ensure_ascii=False)

    # Alarm kaydet (realtime.py izlesin)
    try:
        from realtime import register_alert
        if "ALIM" in signal["verdict"]:
            register_alert(ticker, signal["stop_loss"], target)
    except ImportError:
        pass

    return signal

def run_full_analysis(ticker: str, period: str, no_backtest: bool = False):
    logger.info(f"FULL MODE v4.0 — {ticker}, {period}")

    df = fetch_data(ticker, period=period)
    if df.empty:
        sys.exit(1)

    df = compute_indicators(df)
    df["RS"] = compute_relative_strength(df, ticker, period)

    fm = get_advanced_metrics(ticker, df)
    market_regime = detect_market_regime_advanced(df, period)
    weekly_trend = compute_weekly_trend(df)
    analyst = get_analyst_consensus(ticker)
    insider = get_insider_activity(ticker)
    financials = get_financial_health(ticker)
    seasonality = compute_seasonality(df)
    vol_regime = detect_volatility_regime(df)

    signal = generate_signal(
        df, fm, is_backtest=False, ticker=ticker,
        market_regime=market_regime,
        weekly_trend=weekly_trend,
        analyst=analyst,
        insider=insider,
        financials=financials,
        seasonality=seasonality,
        vol_regime=vol_regime,
    )

    bt = run_backtest(df, period) if not no_backtest else {
        "total_return": 0, "total_trades": 0, "win_rate": 0,
        "max_drawdown": 0, "avg_win": 0, "avg_loss": 0,
    }

    if (
        bt["total_trades"] > 0
        and bt.get("avg_win", 0) > 0
        and bt.get("avg_loss", 0) > 0
    ):
        kelly = compute_kelly(bt["win_rate"], bt["avg_win"], bt["avg_loss"])
    else:
        kelly = {"kelly_pct": 0, "half_kelly": 0}

    probability = get_probability_for_setup(signal["score"], market_regime["regime"])
    rrg = compute_rrg_quadrant(df, ticker, period)

    target = signal["target"]
    confidence = min(abs(signal["score"]) / signal["max_score"] * 100, 100)

    print(f"\n  {signal['emoji']} {signal['verdict']} | Skor: {signal['score']:+d}/{signal['max_score']}")
    print(f"  💰 {signal['close']:.2f} | 🛑 SL:{signal['stop_loss']:.2f} | 🎯 T:{target:.2f}")
    print(f"  📊 Rejim: {market_regime['regime'].upper()} | Hurst: {market_regime['hurst']:.3f} | Chop: {market_regime['choppiness']:.1f}")
    print(f"  📈 Backtest: %{bt['total_return']:.1f} ({bt['total_trades']} işlem)")
    print(f"  🎯 RRG: {rrg['quadrant'].upper()}")
    if probability["enough_data"]:
        print(f"  📊 Tarihsel WR: %{probability['win_rate']:.0f} ({probability['sample_size']} trade)")
    print()

    log_signal_to_outcome_db(ticker, signal["score"], signal["verdict"],
                             market_regime["regime"], signal["close"], target, signal["stop_loss"])

    json_path = os.path.join(JSON_RESULTS_DIR, f"{ticker}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({
            "ticker": ticker,
            "period": period,
            "mode": "full_v4",
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "signal": {
                "score": signal["score"],
                "max_score": signal["max_score"],
                "verdict": signal["verdict"],
                "close": round(signal["close"], 2),
                "stop_loss": round(signal["stop_loss"], 2),
                "target": round(target, 2),
                "rsi": round(signal["rsi"], 2),
                "z_score": round(signal["z_score"], 2),
                "adx": round(safe_float(df["ADX"].iloc[-1]), 1),
                "confidence": round(confidence, 1),
            },
            "metrics": {
                k: (round(v, 4) if isinstance(v, float) else v)
                for k, v in fm.items()
            },
            "regime": market_regime,
            "extended": {
                "weekly_trend": weekly_trend["trend"],
                "analyst_upside_pct": round(analyst["upside_pct"], 1),
                "analyst_target": analyst["target_mean"],
                "insider_action": insider["net_action"],
                "revenue_growth": round(financials["revenue_growth"], 1),
                "debt_to_equity": round(financials["debt_to_equity"], 2),
                "fcf_positive": financials["fcf_positive"],
                "seasonality": seasonality["seasonal_signal"],
                "volatility_regime": vol_regime["regime"],
                "squeeze": compute_squeeze(df)["state"],
                "kelly_half_pct": round(kelly["half_kelly"], 1),
                "rrg_quadrant": rrg["quadrant"],
                "probability_wr": probability.get("win_rate", 0),
                "probability_sample": probability.get("sample_size", 0),
            },
            "backtest": bt,
            "details": [
                {"name": n, "desc": d, "points": p}
                for n, d, _, p in signal["details"]
            ],
        }, f, indent=2, ensure_ascii=False)

    plot_analysis(df, ticker, signal, fm, bt, market_regime, probability)
    
    # Alarm kaydet (realtime.py izlesin)
    try:
        from realtime import register_alert
        if "ALIM" in signal["verdict"]:
            register_alert(ticker, signal["stop_loss"], signal["target"])
    except ImportError:
        pass