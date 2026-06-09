"""
=============================================================
  NASDAQ ANALİZ MOTORU v1.1
  - Teknik indikatörler (BIST motoru ile paylaşımlı)
  - Benchmark: S&P 500 (^GSPC)
  - Temel veri: yfinance (IsYatırım yok)
=============================================================
"""
import sys
import io
import os
import json
import time
import warnings
import argparse
import pandas as pd

warnings.filterwarnings("ignore")
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")

import matplotlib
matplotlib.use("Agg")

import yfinance as yf
from datetime import datetime, timedelta

from config import SCRIPT_DIR, BATCH_DELAY_SEC, JSON_RESULTS_DIR
from utils import logger, safe_float
from indicators import (
    compute_indicators,
    compute_hurst,
    compute_choppiness,
    compute_weekly_trend,
    detect_volatility_regime,
    compute_seasonality,
    compute_rrg_quadrant,
)
from signals import generate_signal
from fundamentals import (
    get_ticker_object,
    get_yfinance_info,
    extract_valuation_metrics,
    get_analyst_consensus,
    get_insider_activity,
    get_financial_health,
)
from backtest import run_backtest

# ── NASDAQ CONFIG ─────────────────────────────────────
BENCHMARK = "^GSPC"
CURRENCY = "$"
CACHE_DIR = os.path.join(SCRIPT_DIR, "cache_nasdaq")
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "output_nasdaq")
CACHE_MAX_AGE_HOURS = 4
os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

_EMPTY_ANALYST = {
    "target_mean": 0, "target_low": 0, "target_high": 0,
    "recommendation": "none", "num_analysts": 0, "upside_pct": 0,
}
_EMPTY_INSIDER = {"net_action": "neutral", "buy_count": 0, "sell_count": 0, "net_shares": 0}
_EMPTY_FINANCIALS = {
    "revenue_growth": 0, "debt_to_equity": 0, "fcf": 0,
    "fcf_positive": False, "margin_trend": "stable",
}
_EMPTY_FM = {
    "pe_ratio": "Veri Yok", "sector_pe": "Veri Yok", "ev_ebitda": "Veri Yok",
    "pddd": "Veri Yok", "div_yield": 0.0, "ath_period": 0.0, "dist_to_ath": 0.0,
    "yabanci_orani": 0.0, "halka_aciklik": 0.0,
    "valuation_status": "Dengeli / Sektörel Paralel",
}


def clean_nasdaq_cache(max_age_days: int = 7):
    """Eski NASDAQ pickle cache dosyalarını temizle."""
    cutoff = datetime.now().timestamp() - max_age_days * 86400
    removed = 0
    for name in os.listdir(CACHE_DIR):
        if not name.endswith(".pkl"):
            continue
        path = os.path.join(CACHE_DIR, name)
        try:
            if os.path.getmtime(path) < cutoff:
                os.remove(path)
                removed += 1
        except OSError:
            pass
    if removed:
        logger.info(f"NASDAQ cache: {removed} eski dosya silindi")


def _normalize_ohlcv(df: pd.DataFrame) -> pd.DataFrame:
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    out = df[["Open", "High", "Low", "Close", "Volume"]].copy()
    out.dropna(inplace=True)
    return out


def fetch_nasdaq_data(ticker: str, period: str = "2y") -> pd.DataFrame:
    """yfinance ile veri — 4 saatlik pickle cache."""
    cache_path = os.path.join(CACHE_DIR, f"{ticker}_{period}.pkl")

    if os.path.exists(cache_path):
        age_hours = (datetime.now().timestamp() - os.path.getmtime(cache_path)) / 3600
        if age_hours < CACHE_MAX_AGE_HOURS:
            logger.info(f"  📦 Cache: {ticker}")
            return pd.read_pickle(cache_path)

    try:
        df = yf.download(ticker, period=period, progress=False, auto_adjust=True)
        if df.empty:
            return pd.DataFrame()
        df = _normalize_ohlcv(df)
        df.to_pickle(cache_path)
        logger.info(f"  ✓ {ticker}: {len(df)} bar")
        return df
    except Exception as e:
        logger.error(f"  ✗ {ticker} veri hatası: {e}")
        return pd.DataFrame()


def compute_relative_strength_nasdaq(
    df: pd.DataFrame,
    period: str,
    bench_df: pd.DataFrame | None = None,
) -> pd.Series:
    """S&P 500'e göre normalize relative strength (BIST RS ile aynı mantık)."""
    try:
        if bench_df is None:
            bench_df = fetch_nasdaq_data(BENCHMARK, period)
        if bench_df.empty or len(bench_df) < 20:
            return pd.Series(1.0, index=df.index)

        common = df.index.intersection(bench_df.index)
        if len(common) < 20:
            return pd.Series(1.0, index=df.index)

        stock_norm = df.loc[common, "Close"] / df.loc[common, "Close"].iloc[0]
        bench_norm = bench_df.loc[common, "Close"] / bench_df.loc[common, "Close"].iloc[0]
        rs = stock_norm / bench_norm.replace(0, pd.NA)
        return rs.reindex(df.index, method="ffill").fillna(1.0)
    except Exception:
        return pd.Series(1.0, index=df.index)


def get_nasdaq_fundamentals(ticker: str, df: pd.DataFrame,
                            stock=None, info: dict | None = None) -> dict:
    """yfinance — US eşikleri (ortak extract_valuation_metrics)."""
    metrics = dict(_EMPTY_FM)

    try:
        if stock is None:
            stock, info = get_ticker_object(ticker)
        elif info is None:
            info = get_yfinance_info(ticker, stock)

        vals = extract_valuation_metrics(ticker, stock, info)
        pe = vals["pe"]
        ev_ebitda = vals["ev_ebitda"]
        pb = vals["pb"]
        info = vals["info"]

        if pe:
            metrics["pe_ratio"] = f"{pe:.2f}"
        if ev_ebitda:
            metrics["ev_ebitda"] = f"{ev_ebitda:.2f}"
        if pb:
            metrics["pddd"] = f"{pb:.2f}"

        dy = info.get("dividendYield")
        if dy and dy > 0:
            metrics["div_yield"] = dy * 100 if dy < 1 else dy

        sector_pe = info.get("sectorTrailingPE")
        if sector_pe:
            metrics["sector_pe"] = f"{sector_pe:.2f}"

        cheap, expensive = 0, 0
        if pe:
            if sector_pe and sector_pe > 0:
                ratio = pe / sector_pe
                if ratio < 0.85:
                    cheap += 1
                elif ratio > 1.30:
                    expensive += 1
            else:
                if pe < 15:
                    cheap += 1
                elif pe > 35:
                    expensive += 1

        if ev_ebitda is not None:
            sector = str(info.get("sector", "")).lower()
            if "financial" not in sector:
                if ev_ebitda < 10:
                    cheap += 1
                elif ev_ebitda > 20:
                    expensive += 1

        if pb:
            if pb < 2.0:
                cheap += 1
            elif pb > 8.0:
                expensive += 1

        if cheap >= 2:
            metrics["valuation_status"] = "Çok Ucuz / İskontolu"
        elif cheap == 1 and expensive == 0:
            metrics["valuation_status"] = "Kısmen Ucuz"
        elif expensive >= 2:
            metrics["valuation_status"] = "Çok Pahalı / Primli"
        elif expensive == 1 and cheap == 0:
            metrics["valuation_status"] = "Kısmen Pahalı"

    except Exception as e:
        logger.warning(f"  ⚠️ Fundamental hatası ({ticker}): {e}")

    try:
        lc = float(df["Close"].iloc[-1])
        ph = float(df["High"].max())
        metrics["ath_period"] = ph
        if ph > 0:
            metrics["dist_to_ath"] = ((ph - lc) / ph) * 100
    except Exception:
        pass

    return metrics


def detect_us_market_regime(period: str = "1y") -> dict:
    """S&P 500 rejimi — XU100 indirmez (BIST detect_market_regime_advanced aksine)."""
    empty = {
        "regime": "neutral", "hurst": 0.5, "choppiness": 50.0,
        "adx": 20.0, "atr_percentile": 50.0, "xu100_regime": "unknown",
    }
    try:
        bench_df = fetch_nasdaq_data(BENCHMARK, period)
        if bench_df.empty or len(bench_df) < 100:
            return empty

        bench_df = compute_indicators(bench_df)
        hurst = compute_hurst(bench_df["Close"])
        choppiness = compute_choppiness(bench_df)
        adx_val = safe_float(bench_df["ADX"].iloc[-1], 20.0)

        if "ATR" in bench_df.columns and len(bench_df) > 60:
            atr_now = float(bench_df["ATR"].iloc[-1])
            atr_pct = float((bench_df["ATR"].tail(60) < atr_now).mean() * 100)
        else:
            atr_pct = 50.0

        trend_score = 0
        if hurst > 0.55:
            trend_score += 2
        elif hurst < 0.45:
            trend_score -= 2
        if choppiness < 38.2:
            trend_score += 2
        elif choppiness > 61.8:
            trend_score -= 2
        if adx_val >= 25:
            trend_score += 1
        elif adx_val < 15:
            trend_score -= 1

        if trend_score >= 3:
            regime = "trend"
        elif trend_score <= -3:
            regime = "range"
        elif atr_pct > 80:
            regime = "volatile"
        else:
            regime = "neutral"

        close = float(bench_df["Close"].iloc[-1])
        ema50 = safe_float(bench_df["EMA50"].iloc[-1])
        ema200 = safe_float(bench_df["EMA200"].iloc[-1])
        if close > ema50 > ema200:
            bench_regime = "bull"
        elif close < ema50 < ema200:
            bench_regime = "bear"
        else:
            bench_regime = "neutral"

        return {
            "regime": regime,
            "hurst": round(hurst, 3),
            "choppiness": round(choppiness, 1),
            "adx": round(adx_val, 1),
            "atr_percentile": round(atr_pct, 1),
            "xu100_regime": bench_regime,  # signals.py anahtar adı; değer S&P 500
            "benchmark": BENCHMARK,
        }
    except Exception as e:
        logger.warning(f"US market regime hatası: {e}")
        return empty


def _export_json(ticker: str, signal: dict, fm: dict, analyst: dict,
                 insider: dict, financials: dict, market_regime: dict,
                 rrg: dict, weekly_trend: dict, bt: dict | None = None) -> str:
    """BIST analysis.py ile uyumlu JSON + NASDAQ özet alanları."""
    target = signal.get("target", 0)
    confidence = min(abs(signal["score"]) / max(signal["max_score"], 1) * 100, 100)

    payload = {
        "ticker": ticker,
        "market": "NASDAQ",
        "currency": CURRENCY,
        "mode": "nasdaq_v1",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "signal": {
            "score": signal["score"],
            "max_score": signal["max_score"],
            "verdict": signal["verdict"],
            "close": round(signal["close"], 2),
            "stop_loss": round(signal["stop_loss"], 2),
            "target": round(target, 2),
            "rsi": round(signal["rsi"], 2),
            "z_score": round(signal.get("z_score", 0), 2),
            "confidence": round(confidence, 1),
        },
        "metrics": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in fm.items()},
        "regime": market_regime,
        "extended": {
            "weekly_trend": weekly_trend.get("trend", "") if weekly_trend else "",
            "analyst_upside_pct": round(analyst.get("upside_pct", 0), 1),
            "analyst_target": analyst.get("target_mean", 0),
            "insider_action": insider.get("net_action", "neutral"),
            "revenue_growth": round(financials.get("revenue_growth", 0), 1),
            "debt_to_equity": round(financials.get("debt_to_equity", 0), 2),
            "fcf_positive": financials.get("fcf_positive", False),
            "rrg_quadrant": rrg.get("quadrant", "unknown"),
            "benchmark": BENCHMARK,
        },
        "backtest": bt or {
            "total_return": 0, "total_trades": 0, "win_rate": 0, "max_drawdown": 0,
        },
        "details": [
            {"name": n, "desc": d, "points": p}
            for n, d, _, p in signal.get("details", [])
        ],
    }

    json_path = os.path.join(JSON_RESULTS_DIR, f"{ticker}.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return json_path


def run_nasdaq_analysis(
    ticker: str,
    period: str = "2y",
    skip_fundamentals: bool = False,
    run_bt: bool = True,
) -> dict:
    """Tam NASDAQ analizi."""
    logger.info(f"📊 NASDAQ Analiz: {ticker} (period={period})")

    df = fetch_nasdaq_data(ticker, period)
    if df.empty:
        logger.error(f"❌ {ticker}: Veri alınamadı")
        return {"error": "Veri alınamadı"}

    bench_df = fetch_nasdaq_data(BENCHMARK, period)
    df = compute_indicators(df)
    df["RS"] = compute_relative_strength_nasdaq(df, period, bench_df)

    if skip_fundamentals:
        fm = dict(_EMPTY_FM)
        analyst, insider, financials = _EMPTY_ANALYST, _EMPTY_INSIDER, _EMPTY_FINANCIALS
    else:
        stock, info = get_ticker_object(ticker)
        fm = get_nasdaq_fundamentals(ticker, df, stock, info)
        analyst = get_analyst_consensus(ticker, stock, info)
        insider = get_insider_activity(ticker, stock)
        financials = get_financial_health(ticker, stock)

    market_regime = detect_us_market_regime(period)
    weekly_trend = compute_weekly_trend(df)
    vol_regime = detect_volatility_regime(df)
    seasonality = compute_seasonality(df)

    signal = generate_signal(
        df, fm, is_backtest=False,
        ticker=ticker,
        market_regime=market_regime,
        weekly_trend=weekly_trend,
        analyst=analyst,
        insider=insider,
        financials=financials,
        seasonality=seasonality,
        vol_regime=vol_regime,
    )

    rrg = compute_rrg_quadrant(df, ticker, period)
    bt = run_backtest(df, period) if run_bt and len(df) >= 201 else None

    _export_json(ticker, signal, fm, analyst, insider, financials, market_regime, rrg, weekly_trend, bt)

    logger.info(f"  ✓ {ticker}: {signal['verdict']} (skor: {signal['score']})")
    return {
        "ticker": ticker,
        "market": "NASDAQ",
        "currency": CURRENCY,
        "close": signal["close"],
        "signal": signal,
        "fundamentals": fm,
        "analyst": analyst,
        "insider": insider,
        "financials": financials,
        "market_regime": market_regime,
        "weekly_trend": weekly_trend,
        "vol_regime": vol_regime,
        "rrg": rrg,
        "backtest": bt,
    }


def run_nasdaq_batch(tickers_csv: str, period: str = "2y", quick: bool = False) -> list:
    """NASDAQ batch — quick modda yfinance .info yok (BIST batch gibi)."""
    tickers = [t.strip().upper() for t in tickers_csv.split(",") if t.strip()]
    total = len(tickers)
    logger.info(f"🇺🇸 NASDAQ BATCH — {total} hisse, period={period}, quick={quick}")

    bench_df = fetch_nasdaq_data(BENCHMARK, period)
    market_regime = detect_us_market_regime(period)
    results = []

    for i, ticker in enumerate(tickers):
        sys.stdout.write(f"[{i + 1}/{total}] {ticker}\n")
        sys.stdout.flush()

        try:
            df = fetch_nasdaq_data(ticker, period)
            if df.empty:
                raise ValueError("Veri yok")
            df = compute_indicators(df)
            df["RS"] = compute_relative_strength_nasdaq(df, period, bench_df)

            if quick:
                fm = dict(_EMPTY_FM)
            else:
                _, info = get_ticker_object(ticker)
                fm = get_nasdaq_fundamentals(ticker, df, None, info)

            weekly_trend = compute_weekly_trend(df)
            vol_regime = detect_volatility_regime(df)
            seasonality = compute_seasonality(df)

            sig = generate_signal(
                df, fm, is_backtest=False,
                ticker=ticker,
                market_regime=market_regime,
                weekly_trend=weekly_trend,
                analyst=_EMPTY_ANALYST,
                insider=_EMPTY_INSIDER,
                financials=_EMPTY_FINANCIALS,
                seasonality=seasonality,
                vol_regime=vol_regime,
            )

            rrg = compute_rrg_quadrant(df, ticker, period)
            results.append({
                "ticker": ticker,
                "verdict": sig["verdict"],
                "score": sig["score"],
                "close": sig["close"],
                "target": round(sig.get("target", 0), 2),
                "rrg_quadrant": rrg["quadrant"],
            })
            logger.info(f"  {ticker}: {sig['verdict']} [{rrg['quadrant']}]")

        except Exception as e:
            logger.error(f"  {ticker}: {e}")
            results.append({
                "ticker": ticker, "verdict": "ERROR", "score": 0,
                "close": 0, "target": 0, "rrg_quadrant": "unknown",
            })

        if i < total - 1:
            time.sleep(BATCH_DELAY_SEC)

    output_path = os.path.join(JSON_RESULTS_DIR, "nasdaq_batch_result.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump({
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "period": period,
            "count": len(results),
            "benchmark": BENCHMARK,
            "market_regime": market_regime,
            "results": results,
        }, f, indent=2, ensure_ascii=False)

    logger.info(f"✓ {len(results)} hisse → {output_path}")
    print(f"\n✓ {len(results)} hisse → {output_path}")
    return results


def run_nasdaq_backtest(ticker: str, period: str = "5y") -> dict:
    df = fetch_nasdaq_data(ticker, period)
    if df.empty or len(df) < 201:
        return {
            "total_return": 0, "total_trades": 0, "win_rate": 0,
            "max_drawdown": 0, "avg_win": 0, "avg_loss": 0,
        }
    df = compute_indicators(df)
    return run_backtest(df, period)


def parse_args():
    parser = argparse.ArgumentParser(description="NASDAQ Analiz Motoru v1.1")
    parser.add_argument("ticker", nargs="?")
    parser.add_argument("--period", default="2y", choices=["3mo", "6mo", "1y", "2y", "5y"])
    parser.add_argument("--batch", type=str, default="")
    parser.add_argument("--backtest", action="store_true")
    parser.add_argument("--quick", action="store_true", help="Fundamental atla (tek hisse veya batch)")
    parser.add_argument("--no-backtest", action="store_true", help="Tam analizde backtest atla")
    return parser.parse_args()


def main():
    args = parse_args()
    clean_nasdaq_cache()

    if args.batch:
        run_nasdaq_batch(args.batch, args.period, quick=args.quick)
        return

    ticker = (args.ticker or input("  Ticker (örn: AAPL): ").strip()).upper()

    if args.backtest:
        result = run_nasdaq_backtest(ticker, args.period)
        print(f"\n📊 Backtest: {ticker}")
        print(f"  Toplam Getiri: %{result['total_return']:.1f}")
        print(f"  İşlem Sayısı: {result['total_trades']}")
        print(f"  Win Rate: %{result['win_rate']:.1f}")
        print(f"  Max Drawdown: %{result['max_drawdown']:.1f}")
        return

    result = run_nasdaq_analysis(
        ticker, args.period,
        skip_fundamentals=args.quick,
        run_bt=not args.no_backtest,
    )
    if "error" in result:
        print(f"❌ {result['error']}")
        return

    sig = result["signal"]
    fm = result["fundamentals"]
    analyst = result["analyst"]

    print(f"\n{'=' * 50}")
    print(f"  🇺🇸 {ticker} | {CURRENCY}{sig['close']:.2f}")
    print(f"  {sig['emoji']} {sig['verdict']} (Skor: {sig['score']}/{sig['max_score']})")
    print(f"{'=' * 50}")
    print(f"  RSI: {sig['rsi']:.1f} | Rejim: {sig['regime']}")
    print(f"  Stop: {CURRENCY}{sig['stop_loss']:.2f} | Hedef: {CURRENCY}{sig['target']:.2f}")
    print(f"  F/K: {fm['pe_ratio']} | EV/EBITDA: {fm['ev_ebitda']}")
    print(f"  Değerleme: {fm['valuation_status']}")
    if analyst["num_analysts"] > 0:
        print(
            f"  Analist ({analyst['num_analysts']}): Hedef {CURRENCY}{analyst['target_mean']:.0f} "
            f"(%{analyst['upside_pct']:.0f})"
        )
    print(f"  RRG: {result['rrg']['quadrant']}")
    if result.get("backtest"):
        bt = result["backtest"]
        print(f"  Backtest: %{bt['total_return']:.1f} ({bt['total_trades']} işlem, WR %{bt['win_rate']:.0f})")
    print(f"{'=' * 50}")
    print(f"\n  JSON: {JSON_RESULTS_DIR}\\{ticker}.json")


if __name__ == "__main__":
    main()
