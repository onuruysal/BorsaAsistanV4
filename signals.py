"""Sinyal üretimi — Adaptive Scoring + Correlation Weighting"""
import numpy as np
import pandas as pd

from config import (GREEN, RED, YELLOW, BLUE, PURPLE, LGRAY,
                    REGIME_WEIGHTS, MAX_GROUP_SCORE)
from utils import safe_float, safe_int, compute_target_price
from indicators import (detect_divergence, compute_stoch_rsi, compute_squeeze,
                        compute_obv, find_support_resistance, compute_fibonacci,
                        compute_volume_profile, detect_fair_value_gaps)


def generate_signal(df: pd.DataFrame, f_metrics: dict = None,
                    is_backtest: bool = False,
                    ticker: str | None = None,
                    market_regime: dict = None,
                    weekly_trend: dict = None,
                    analyst: dict = None,
                    insider: dict = None,
                    financials: dict = None,
                    seasonality: dict = None,
                    vol_regime: dict = None) -> dict:

    if len(df) < 2:
        return {"score": 0, "max_score": sum(MAX_GROUP_SCORE.values()), "verdict": "Yetersiz Veri",
                "verdict_color": YELLOW, "emoji": "❓", "details": [],
                "rsi": 50.0, "close": 0.0, "stop_loss": 0.0, "target": 0.0,
                "z_score": 0.0}

    last, prev = df.iloc[-1], df.iloc[-2]
    close_val = float(last["Close"])
    prev_close = float(prev["Close"])

    regime = "neutral"
    if market_regime:
        regime = market_regime.get("regime", "neutral")

    raw_details = []

    # ─── TREND GROUP ──────────────────────────────────
    ema20, ema50 = safe_float(last["EMA20"]), safe_float(last["EMA50"])
    if close_val > ema20 > ema50:
        raw_details.append(("EMA Trend", "↑ Fiyat > EMA20 > EMA50", GREEN, 2, "trend"))
    elif close_val < ema20 < ema50:
        raw_details.append(("EMA Trend", "↓ Fiyat < EMA20 < EMA50", RED, -2, "trend"))
    else:
        raw_details.append(("EMA Trend", "→ Karışık / Yatay", YELLOW, 0, "trend"))

    ema200 = safe_float(last["EMA200"])
    if close_val > ema200:
        raw_details.append(("EMA200", "↑ Fiyat > EMA200", GREEN, 1, "trend"))
    else:
        raw_details.append(("EMA200", "↓ Fiyat < EMA200", RED, -1, "trend"))

    macd_now, macd_sig = safe_float(last["MACD"]), safe_float(last["MACD_sig"])
    p_macd, p_sig = safe_float(prev["MACD"]), safe_float(prev["MACD_sig"])
    if p_macd < p_sig and macd_now > macd_sig:
        raw_details.append(("MACD", "↑ Boğa Kesişimi", GREEN, 2, "trend"))
    elif p_macd > p_sig and macd_now < macd_sig:
        raw_details.append(("MACD", "↓ Ayı Kesişimi", RED, -2, "trend"))
    elif macd_now > macd_sig:
        raw_details.append(("MACD", "↑ Pozitif Momentum", GREEN, 1, "trend"))
    else:
        raw_details.append(("MACD", "↓ Negatif Momentum", RED, -1, "trend"))

    span_a, span_b = safe_float(last["Ichi_SpanA"]), safe_float(last["Ichi_SpanB"])
    cloud_top = max(span_a, span_b)
    cloud_bottom = min(span_a, span_b)
    if cloud_top > 0:
        if close_val > cloud_top:
            raw_details.append(("Ichimoku", "↑ Bulut üzerinde", GREEN, 1, "trend"))
        elif close_val < cloud_bottom:
            raw_details.append(("Ichimoku", "↓ Bulut altında", RED, -1, "trend"))
        else:
            raw_details.append(("Ichimoku", "→ Bulut içinde", YELLOW, 0, "trend"))

    if weekly_trend:
        if weekly_trend["trend"] == "bullish":
            raw_details.append(("Haftalık Trend", "↑ Haftalık yükseliş teyidi", GREEN, 2, "trend"))
        elif weekly_trend["trend"] == "bearish":
            raw_details.append(("Haftalık Trend", "↓ Haftalık düşüş", RED, -2, "trend"))
        else:
            raw_details.append(("Haftalık Trend", "→ Nötr", YELLOW, 0, "trend"))

    # ─── MOMENTUM GROUP ──────────────────────────────
    rsi_val = safe_float(last["RSI"], 50.0)
    if rsi_val < 30:
        raw_details.append(("RSI", f"↑ Aşırı Satım ({rsi_val:.1f})", GREEN, 2, "momentum"))
    elif rsi_val > 70:
        raw_details.append(("RSI", f"↓ Aşırı Alım ({rsi_val:.1f})", RED, -2, "momentum"))
    elif rsi_val >= 60:
        raw_details.append(("RSI", f"↑ Güçlü İvme ({rsi_val:.1f})", GREEN, 1, "momentum"))
    elif rsi_val <= 40:
        raw_details.append(("RSI", f"↓ Zayıf İvme ({rsi_val:.1f})", RED, -1, "momentum"))
    else:
        raw_details.append(("RSI", f"→ Nötr ({rsi_val:.1f})", YELLOW, 0, "momentum"))

    adx_val = safe_float(last["ADX"])
    di_p, di_m = safe_float(last["DI+"]), safe_float(last["DI-"])
    if adx_val >= 25 and di_p > di_m:
        raw_details.append(("ADX", f"↑ Güçlü yükseliş (ADX={adx_val:.0f})", GREEN, 2, "momentum"))
    elif adx_val >= 25 and di_m > di_p:
        raw_details.append(("ADX", f"↓ Güçlü düşüş (ADX={adx_val:.0f})", RED, -2, "momentum"))
    elif adx_val < 20:
        raw_details.append(("ADX", f"→ Trend yok (ADX={adx_val:.0f})", YELLOW, 0, "momentum"))
    else:
        raw_details.append(("ADX", f"→ Zayıf trend (ADX={adx_val:.0f})", LGRAY, 0, "momentum"))

    stoch = compute_stoch_rsi(df)
    if stoch["cross_up"] and stoch["k"] < 30:
        raw_details.append(("StochRSI", f"↑ Aşırı satımda kesişim (K={stoch['k']:.0f})", GREEN, 2, "momentum"))
    elif stoch["cross_down"] and stoch["k"] > 70:
        raw_details.append(("StochRSI", f"↓ Aşırı alımda kesişim (K={stoch['k']:.0f})", RED, -2, "momentum"))
    elif stoch["k"] < 20:
        raw_details.append(("StochRSI", f"↑ Aşırı satım (K={stoch['k']:.0f})", GREEN, 1, "momentum"))
    elif stoch["k"] > 80:
        raw_details.append(("StochRSI", f"↓ Aşırı alım (K={stoch['k']:.0f})", RED, -1, "momentum"))
    else:
        raw_details.append(("StochRSI", f"→ Nötr (K={stoch['k']:.0f})", LGRAY, 0, "momentum"))

    sq = compute_squeeze(df)
    if sq["state"] == "squeeze":
        raw_details.append(("Squeeze", "⚡ Sıkışma aktif — patlama bekleniyor", YELLOW, 0, "momentum"))
    elif sq["state"] == "firing_up":
        raw_details.append(("Squeeze", "↑ Yukarı patlama!", GREEN, 2, "momentum"))
    elif sq["state"] == "firing_down":
        raw_details.append(("Squeeze", "↓ Aşağı patlama!", RED, -2, "momentum"))
    else:
        raw_details.append(("Squeeze", "→ Normal", LGRAY, 0, "momentum"))

    # ─── VOLUME GROUP ─────────────────────────────────
    vol_val, vol_ma = safe_float(last["Volume"]), safe_float(last["Vol_MA20"])
    if vol_ma > 0 and vol_val > 1.5 * vol_ma:
        if close_val > prev_close:
            raw_details.append(("Hacim", "↑ Yüksek hacim alış", GREEN, 1, "volume"))
        else:
            raw_details.append(("Hacim", "↓ Yüksek hacim satış", RED, -1, "volume"))
    else:
        raw_details.append(("Hacim", "→ Normal hacim", LGRAY, 0, "volume"))

    obv_data = compute_obv(df)
    if obv_data["trend"] == "hidden_bull":
        raw_details.append(("OBV", "↑ Gizli akümülasyon", GREEN, 2, "volume"))
    elif obv_data["trend"] == "confirm_bull" and obv_data["above_ema"]:
        raw_details.append(("OBV", "↑ Yükseliş teyitli", GREEN, 1, "volume"))
    elif obv_data["trend"] == "hidden_bear":
        raw_details.append(("OBV", "↓ Gizli dağıtım", RED, -2, "volume"))
    elif obv_data["trend"] == "confirm_bear":
        raw_details.append(("OBV", "↓ Düşüş teyitli", RED, -1, "volume"))
    else:
        raw_details.append(("OBV", "→ Nötr", LGRAY, 0, "volume"))

    vwap_val = safe_float(last["VWAP"], close_val)
    if close_val > vwap_val * 1.01:
        raw_details.append(("VWAP", "↑ VWAP üzerinde", GREEN, 1, "volume"))
    elif close_val < vwap_val * 0.99:
        raw_details.append(("VWAP", "↓ VWAP altında", RED, -1, "volume"))
    else:
        raw_details.append(("VWAP", "→ VWAP civarı", LGRAY, 0, "volume"))

    # ─── REVERSION GROUP ──────────────────────────────
    bb_upper, bb_lower = safe_float(last["BB_upper"], close_val), safe_float(last["BB_lower"], close_val)
    bb_range = bb_upper - bb_lower
    bb_pos = (close_val - bb_lower) / bb_range if bb_range != 0 else 0.5
    if close_val < bb_lower:
        raw_details.append(("Bollinger", "↑ Alt bant altında", GREEN, 2, "reversion"))
    elif close_val > bb_upper:
        raw_details.append(("Bollinger", "↓ Üst bant üstünde", RED, -1, "reversion"))
    else:
        raw_details.append(("Bollinger", f"→ Bant içi (%{bb_pos*100:.0f})", YELLOW, 0, "reversion"))

    z_val = safe_float(last["Z_Score"])
    if z_val < -2.0:
        raw_details.append(("Z-Score", f"↑ Aşırı negatif ({z_val:.2f})", GREEN, 2, "reversion"))
    elif z_val > 2.0:
        raw_details.append(("Z-Score", f"↓ Aşırı pozitif ({z_val:.2f})", RED, -2, "reversion"))
    else:
        raw_details.append(("Z-Score", f"→ Normal ({z_val:.2f})", LGRAY, 0, "reversion"))

    rsi_div = detect_divergence(df["Close"], df["RSI"], lookback=30)
    if rsi_div == "bullish":
        raw_details.append(("RSI Diverg.", "↑ Boğa uyumsuzluğu", GREEN, 2, "reversion"))
    elif rsi_div == "bearish":
        raw_details.append(("RSI Diverg.", "↓ Ayı uyumsuzluğu", RED, -2, "reversion"))
    else:
        raw_details.append(("RSI Diverg.", "→ Uyumsuzluk yok", LGRAY, 0, "reversion"))

    macd_div = detect_divergence(df["Close"], df["MACD"], lookback=30)
    if macd_div == "bullish":
        raw_details.append(("MACD Diverg.", "↑ Boğa uyumsuzluğu", GREEN, 2, "reversion"))
    elif macd_div == "bearish":
        raw_details.append(("MACD Diverg.", "↓ Ayı uyumsuzluğu", RED, -2, "reversion"))
    else:
        raw_details.append(("MACD Diverg.", "→ Uyumsuzluk yok", LGRAY, 0, "reversion"))

    # ─── STRUCTURE GROUP ──────────────────────────────
    sr = find_support_resistance(df)
    if sr["dist_to_support_pct"] < 2.0:
        raw_details.append(("S/R", f"↑ Desteğe yakın (%{sr['dist_to_support_pct']:.1f})", GREEN, 1, "structure"))
    elif sr["dist_to_resistance_pct"] < 2.0:
        raw_details.append(("S/R", f"↓ Dirence yakın (%{sr['dist_to_resistance_pct']:.1f})", RED, -1, "structure"))
    else:
        raw_details.append(("S/R", f"→ S:%{sr['dist_to_support_pct']:.1f} R:%{sr['dist_to_resistance_pct']:.1f}", LGRAY, 0, "structure"))

    fib = compute_fibonacci(df)
    if fib["zone"] in ["0.618", "0.786", "1.0"]:
        raw_details.append(("Fibonacci", f"↑ Derin düzeltme ({fib['zone']})", GREEN, 1, "structure"))
    elif fib["zone"] in ["0.0", "0.236"]:
        raw_details.append(("Fibonacci", f"↓ Tepe bölgesi ({fib['zone']})", RED, -1, "structure"))
    else:
        raw_details.append(("Fibonacci", f"→ Fib: {fib['zone']}", LGRAY, 0, "structure"))

    vp = compute_volume_profile(df)
    if vp["close_near_poc"]:
        raw_details.append(("Vol.Profile", "⚡ POC seviyesinde — karar noktası", YELLOW, 0, "structure"))
    elif close_val < vp["value_area_low"]:
        raw_details.append(("Vol.Profile", "↑ Value Area altında", GREEN, 1, "structure"))
    elif close_val > vp["value_area_high"]:
        raw_details.append(("Vol.Profile", "↓ Value Area üstünde", RED, -1, "structure"))
    else:
        raw_details.append(("Vol.Profile", "→ Value Area içinde", LGRAY, 0, "structure"))

    fvg = detect_fair_value_gaps(df)
    if fvg["signal"] == "bullish":
        raw_details.append(("FVG", f"↑ Boğa FVG ({fvg['bullish_fvg']})", GREEN, 1, "structure"))
    elif fvg["signal"] == "bearish":
        raw_details.append(("FVG", f"↓ Ayı FVG ({fvg['bearish_fvg']})", RED, -1, "structure"))
    else:
        raw_details.append(("FVG", "→ FVG yok", LGRAY, 0, "structure"))

    # ─── FUNDAMENTAL GROUP ────────────────────────────
    if f_metrics and not is_backtest:
        vs = f_metrics.get("valuation_status", "Dengeli / Sektörel Paralel")
        if vs == "Çok Ucuz / İskontolu":
            raw_details.append(("Değerleme", "↑ Çok ucuz", GREEN, 3, "fundamental"))
        elif vs == "Kısmen Ucuz":
            raw_details.append(("Değerleme", "↑ Kısmen ucuz", GREEN, 1, "fundamental"))
        elif vs == "Çok Pahalı / Primli":
            raw_details.append(("Değerleme", "↓ Çok pahalı", RED, -3, "fundamental"))
        elif vs == "Kısmen Pahalı":
            raw_details.append(("Değerleme", "↓ Kısmen pahalı", RED, -1, "fundamental"))
        else:
            raw_details.append(("Değerleme", "→ Dengeli", LGRAY, 0, "fundamental"))
            
    if analyst and analyst.get("num_analysts", 0) > 0:
        if analyst["upside_pct"] > 20:
            raw_details.append(("Analist", f"↑ Hedef: %{analyst['upside_pct']:.0f} yukarı ({analyst['num_analysts']})", GREEN, 2, "fundamental"))
        elif analyst["upside_pct"] > 5:
            raw_details.append(("Analist", f"↑ Hedef: %{analyst['upside_pct']:.0f} yukarı", GREEN, 1, "fundamental"))
        elif analyst["upside_pct"] < -10:
            raw_details.append(("Analist", f"↓ Hedef: %{analyst['upside_pct']:.0f} aşağı", RED, -2, "fundamental"))
        else:
            raw_details.append(("Analist", f"→ Hedef: %{analyst['upside_pct']:.0f}", LGRAY, 0, "fundamental"))

    if insider:
        if insider["net_action"] == "buying":
            raw_details.append(("Insider", f"↑ Yönetim alıyor ({insider['buy_count']})", GREEN, 2, "fundamental"))
        elif insider["net_action"] == "selling":
            raw_details.append(("Insider", f"↓ Yönetim satıyor ({insider['sell_count']})", RED, -1, "fundamental"))
        else:
            raw_details.append(("Insider", "→ Nötr aktivite", LGRAY, 0, "fundamental"))

    if financials:
        health_score = 0
        if financials["revenue_growth"] > 15: health_score += 1
        elif financials["revenue_growth"] < -10: health_score -= 1
        if financials["fcf_positive"]: health_score += 1
        else: health_score -= 1
        if financials["debt_to_equity"] > 2.0: health_score -= 1
        if financials["margin_trend"] == "expanding": health_score += 1
        elif financials["margin_trend"] == "shrinking": health_score -= 1

        if health_score >= 2:
            raw_details.append(("Finansal", f"↑ Sağlıklı (gelir +%{financials['revenue_growth']:.0f})", GREEN, 2, "fundamental"))
        elif health_score <= -2:
            raw_details.append(("Finansal", f"↓ Zayıf (D/E={financials['debt_to_equity']:.1f})", RED, -2, "fundamental"))
        elif health_score == 1:
            raw_details.append(("Finansal", "↑ Kabul edilebilir", GREEN, 1, "fundamental"))
        elif health_score == -1:
            raw_details.append(("Finansal", "↓ Dikkat", RED, -1, "fundamental"))
        else:
            raw_details.append(("Finansal", "→ Nötr", LGRAY, 0, "fundamental"))

    # ─── CONTEXT GROUP ────────────────────────────────
    if market_regime:
        if market_regime.get("xu100_regime") == "bull":
            raw_details.append(("Piyasa Rejimi", "↑ XU100 boğa", GREEN, 1, "context"))
        elif market_regime.get("xu100_regime") == "bear":
            raw_details.append(("Piyasa Rejimi", "↓ XU100 ayı — DİKKAT", RED, -2, "context"))
        else:
            raw_details.append(("Piyasa Rejimi", "→ XU100 nötr", YELLOW, 0, "context"))

    if seasonality:
        if seasonality["seasonal_signal"] == "bullish":
            raw_details.append(("Sezonsellik", f"↑ Bu ay ort: +%{seasonality['current_month_avg']:.1f}", GREEN, 1, "context"))
        elif seasonality["seasonal_signal"] == "bearish":
            raw_details.append(("Sezonsellik", f"↓ Bu ay ort: %{seasonality['current_month_avg']:.1f}", RED, -1, "context"))
        else:
            raw_details.append(("Sezonsellik", f"→ Nötr (%{seasonality['current_month_avg']:.1f})", LGRAY, 0, "context"))

    if vol_regime:
        if vol_regime["regime"] == "low" and not vol_regime["expanding"]:
            raw_details.append(("Volatilite", "⚡ Düşük vol — breakout beklentisi", YELLOW, 0, "context"))
        elif vol_regime["regime"] == "high" and vol_regime["expanding"]:
            raw_details.append(("Volatilite", "↓ Yüksek & artan vol — riskli", RED, -1, "context"))
        else:
            raw_details.append(("Volatilite", f"→ Normal (pctl: %{vol_regime['atr_percentile']:.0f})", LGRAY, 0, "context"))

    if "RS" in df.columns and len(df) > 20:
        rs_c = safe_float(df["RS"].iloc[-1], 1.0)
        rs_p = safe_float(df["RS"].iloc[-20], 1.0)
        if rs_c > rs_p * 1.05:
            raw_details.append(("RS", "↑ Endeksten güçlü", GREEN, 1, "context"))
        elif rs_c < rs_p * 0.95:
            raw_details.append(("RS", "↓ Endeksten zayıf", RED, -1, "context"))
        else:
            raw_details.append(("RS", "→ Paralel", LGRAY, 0, "context"))

    cdl_h = safe_int(last["CDL_Hammer"])
    cdl_be = safe_int(last["CDL_BullEngulf"])
    cdl_bre = safe_int(last["CDL_BearEngulf"])
    cdl_ss = safe_int(last["CDL_ShootStar"])
    if cdl_h or cdl_be:
        raw_details.append(("Mum", f"↑ {'Hammer' if cdl_h else 'BullEngulf'}", GREEN, 1, "context"))
    elif cdl_bre or cdl_ss:
        raw_details.append(("Mum", f"↓ {'ShootStar' if cdl_ss else 'BearEngulf'}", RED, -1, "context"))
    else:
        raw_details.append(("Mum", "→ Formasyon yok", LGRAY, 0, "context"))
        
    # ─── ML MODEL ─────────────────────────────────────
    if not is_backtest:
        try:
            from ml_model import predict_from_df
            ml = predict_from_df(df, ticker=ticker)
        except ImportError:
            ml = None
        except Exception:
            ml = None

        if ml and ml.get("ml_signal") not in (None, "no_model", "no_features"):
            if ml["ml_signal"] == "strong_buy":
                raw_details.append(("ML Model", f"↑ Güçlü Alım (%{ml['ml_probability']*100:.0f})", GREEN, 2, "ml"))
            elif ml["ml_signal"] == "buy":
                raw_details.append(("ML Model", f"↑ Alım (%{ml['ml_probability']*100:.0f})", GREEN, 1, "ml"))
            elif ml["ml_signal"] == "strong_sell":
                raw_details.append(("ML Model", f"↓ Güçlü Satım (%{ml['ml_probability']*100:.0f})", RED, -2, "ml"))
            elif ml["ml_signal"] == "sell":
                raw_details.append(("ML Model", f"↓ Satım (%{ml['ml_probability']*100:.0f})", RED, -1, "ml"))
            else:
                raw_details.append(("ML Model", f"→ Nötr (%{ml['ml_probability']*100:.0f})", LGRAY, 0, "ml"))
                
    # ══════════════════════════════════════════════════
    # ADAPTIVE SCORING + CORRELATION WEIGHTING
    # ══════════════════════════════════════════════════

    regime_w = REGIME_WEIGHTS.get(regime, REGIME_WEIGHTS["neutral"])

    group_raw_scores = {}
    for name, desc, color, pts, group in raw_details:
        if group not in group_raw_scores:
            group_raw_scores[group] = 0
        group_raw_scores[group] += pts

    score = 0
    for group, raw_score in group_raw_scores.items():
        weight = regime_w.get(group, 1.0)
        weighted = raw_score * weight
        max_g = MAX_GROUP_SCORE.get(group, 5)
        capped = max(-max_g, min(max_g, weighted))
        score += capped

    score = int(round(score))
    max_score = sum(MAX_GROUP_SCORE.values())

    if score >= 10:    verdict, vc, emoji = "🚀 GÜÇLÜ ALIM", GREEN, "🚀"
    elif score >= 5:   verdict, vc, emoji = "📈 ALIM", "#69f0ae", "📈"
    elif score <= -10: verdict, vc, emoji = "🔻 GÜÇLÜ SATIM", RED, "🔻"
    elif score <= -5:  verdict, vc, emoji = "📉 SATIM", "#ff7961", "📉"
    else:              verdict, vc, emoji = "⏳ BEKLE / NÖTR", YELLOW, "⏳"

    details = [(name, desc, color, pts) for name, desc, color, pts, _ in raw_details]

    atr_val = safe_float(last["ATR"])
    stop_loss = close_val - (2 * atr_val)
    target = compute_target_price(close_val, stop_loss)

    return {
        "score": score, "max_score": max_score, "verdict": verdict,
        "verdict_color": vc, "emoji": emoji, "details": details,
        "rsi": rsi_val, "close": close_val, "stop_loss": stop_loss,
        "target": target, "z_score": z_val, "regime": regime,
    }