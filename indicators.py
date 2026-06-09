"""Teknik indikatörler — temel ve gelişmiş"""
import math
import numpy as np
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta

from ta.trend import MACD, EMAIndicator, IchimokuIndicator, ADXIndicator
from ta.momentum import RSIIndicator, StochRSIIndicator
from ta.volatility import BollingerBands, AverageTrueRange

from utils import safe_float, safe_int


def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
    close, high, low, o = df["Close"], df["High"], df["Low"], df["Open"]

    df["EMA20"] = EMAIndicator(close, window=20).ema_indicator()
    df["EMA50"] = EMAIndicator(close, window=50).ema_indicator()
    df["EMA200"] = EMAIndicator(close, window=200).ema_indicator()

    macd_obj = MACD(close)
    df["MACD"] = macd_obj.macd()
    df["MACD_sig"] = macd_obj.macd_signal()
    df["MACD_hist"] = macd_obj.macd_diff()

    df["RSI"] = RSIIndicator(close, window=14).rsi()

    bb = BollingerBands(close, window=20, window_dev=2)
    df["BB_upper"] = bb.bollinger_hband()
    df["BB_lower"] = bb.bollinger_lband()

    df["Vol_MA20"] = df["Volume"].rolling(20).mean()
    df["ATR"] = AverageTrueRange(high, low, close, window=14).average_true_range()

    ema50_std = close.rolling(50).std()
    df["Z_Score"] = (close - df["EMA50"]) / ema50_std.replace(0, np.nan)

    ichi = IchimokuIndicator(high=high, low=low)
    df["Ichi_SpanA"] = ichi.ichimoku_a()
    df["Ichi_SpanB"] = ichi.ichimoku_b()

    adx_obj = ADXIndicator(high, low, close, window=14)
    df["ADX"] = adx_obj.adx()
    df["DI+"] = adx_obj.adx_pos()
    df["DI-"] = adx_obj.adx_neg()

    tp = (high + low + close) / 3
    df["VWAP"] = (tp * df["Volume"]).rolling(20).sum() / df["Volume"].rolling(20).sum().replace(0, np.nan)

    body = abs(close - o)
    full_range = high - low
    upper_wick = high - np.maximum(o, close)
    lower_wick = np.minimum(o, close) - low

    df["CDL_Hammer"] = ((lower_wick >= body * 2) & (upper_wick <= body * 0.5) & (full_range > 0)).astype(int)
    df["CDL_BullEngulf"] = ((close.shift(1) < o.shift(1)) & (close > o) & (close > o.shift(1)) & (o < close.shift(1))).astype(int)
    df["CDL_BearEngulf"] = ((close.shift(1) > o.shift(1)) & (close < o) & (close < o.shift(1)) & (o > close.shift(1))).astype(int)
    df["CDL_ShootStar"] = ((upper_wick >= body * 2) & (lower_wick <= body * 0.5) & (full_range > 0)).astype(int)
    df["CDL_Doji"] = ((body <= full_range * 0.1) & (full_range > 0)).astype(int)

    return df


# ─── HURST EXPONENT ───────────────────────────────────────

def compute_hurst(series: pd.Series, max_lag: int = 100) -> float:
    series = series.dropna()
    if len(series) < max_lag * 2:
        return 0.5
    try:
        lags = range(2, min(max_lag, len(series) // 4))
        tau = []
        for lag in lags:
            diff = series.values[lag:] - series.values[:-lag]
            std = np.std(diff)
            if std > 0:
                tau.append(std)
            else:
                tau.append(1e-10)
        if len(tau) < 5:
            return 0.5
        reg = np.polyfit(np.log(list(lags)[:len(tau)]), np.log(tau), 1)
        return float(reg[0])
    except Exception:
        return 0.5


# ─── CHOPPINESS INDEX ─────────────────────────────────────

def compute_choppiness(df: pd.DataFrame, period: int = 14) -> float:
    if len(df) < period + 5:
        return 50.0
    try:
        high = df["High"].rolling(period).max()
        low = df["Low"].rolling(period).min()
        atr_sum = df["ATR"].rolling(period).sum()
        hl_diff = (high - low).replace(0, np.nan)
        ci = 100 * np.log10(atr_sum / hl_diff) / np.log10(period)
        val = float(ci.iloc[-1])
        return val if not math.isnan(val) else 50.0
    except Exception:
        return 50.0


# ─── MARKET REGIME ────────────────────────────────────────

def detect_market_regime_advanced(df: pd.DataFrame, period: str) -> dict:
    hurst = compute_hurst(df["Close"])
    choppiness = compute_choppiness(df)
    adx_val = safe_float(df["ADX"].iloc[-1]) if "ADX" in df.columns else 20

    if "ATR" in df.columns and len(df) > 60:
        atr_now = float(df["ATR"].iloc[-1])
        atr_pct = float((df["ATR"].tail(60) < atr_now).mean() * 100)
    else:
        atr_pct = 50.0

    trend_score = 0
    if hurst > 0.55: trend_score += 2
    elif hurst < 0.45: trend_score -= 2
    if choppiness < 38.2: trend_score += 2
    elif choppiness > 61.8: trend_score -= 2
    if adx_val >= 25: trend_score += 1
    elif adx_val < 15: trend_score -= 1

    if trend_score >= 3:
        regime = "trend"
    elif trend_score <= -3:
        regime = "range"
    elif atr_pct > 80:
        regime = "volatile"
    else:
        regime = "neutral"

    xu100_regime = "unknown"
    try:
        xu = yf.download("XU100.IS", period=period, auto_adjust=True, progress=False)
        if not xu.empty and len(xu) > 200:
            xu.columns = [c[0] if isinstance(c, tuple) else c for c in xu.columns]
            xclose = xu["Close"]
            xema50 = float(EMAIndicator(xclose, window=50).ema_indicator().iloc[-1])
            xema200 = float(EMAIndicator(xclose, window=200).ema_indicator().iloc[-1])
            xlast = float(xclose.iloc[-1])
            if xlast > xema50 > xema200:
                xu100_regime = "bull"
            elif xlast < xema50 < xema200:
                xu100_regime = "bear"
            else:
                xu100_regime = "neutral"
    except Exception:
        pass

    return {
        "regime": regime,
        "hurst": round(hurst, 3),
        "choppiness": round(choppiness, 1),
        "adx": round(adx_val, 1),
        "atr_percentile": round(atr_pct, 1),
        "xu100_regime": xu100_regime,
    }


# ─── DIVERGENCE ──────────────────────────────────────────

def detect_divergence(price: pd.Series, indicator: pd.Series, lookback: int = 20) -> str:
    if len(price) < lookback + 5:
        return "none"
    p = price.iloc[-lookback:]
    ind = indicator.iloc[-lookback:]

    p_min_idx = []
    for i in range(2, len(p) - 2):
        if p.iloc[i] <= p.iloc[i-1] and p.iloc[i] <= p.iloc[i-2] and \
           p.iloc[i] <= p.iloc[i+1] and p.iloc[i] <= p.iloc[i+2]:
            p_min_idx.append(i)

    p_max_idx = []
    for i in range(2, len(p) - 2):
        if p.iloc[i] >= p.iloc[i-1] and p.iloc[i] >= p.iloc[i-2] and \
           p.iloc[i] >= p.iloc[i+1] and p.iloc[i] >= p.iloc[i+2]:
            p_max_idx.append(i)

    if len(p_min_idx) >= 2:
        i1, i2 = p_min_idx[-2], p_min_idx[-1]
        if p.iloc[i2] < p.iloc[i1] and ind.iloc[i2] > ind.iloc[i1]:
            return "bullish"

    if len(p_max_idx) >= 2:
        i1, i2 = p_max_idx[-2], p_max_idx[-1]
        if p.iloc[i2] > p.iloc[i1] and ind.iloc[i2] < ind.iloc[i1]:
            return "bearish"

    return "none"


# ─── MULTI-TIMEFRAME ─────────────────────────────────────

def compute_weekly_trend(df: pd.DataFrame) -> dict:
    weekly = df.resample('W').agg({
        'Open': 'first', 'High': 'max', 'Low': 'min',
        'Close': 'last', 'Volume': 'sum'
    }).dropna()

    if len(weekly) < 50:
        return {"trend": "neutral", "ema20_above_ema50": False, "rsi": 50.0}

    close = weekly["Close"]
    ema20 = EMAIndicator(close, window=20).ema_indicator()
    ema50 = EMAIndicator(close, window=50).ema_indicator()
    rsi = RSIIndicator(close, window=14).rsi()

    last_close = float(close.iloc[-1])
    last_ema20 = float(ema20.iloc[-1])
    last_ema50 = float(ema50.iloc[-1])
    last_rsi = float(rsi.iloc[-1])

    if last_close > last_ema20 > last_ema50:
        trend = "bullish"
    elif last_close < last_ema20 < last_ema50:
        trend = "bearish"
    else:
        trend = "neutral"

    return {"trend": trend, "ema20_above_ema50": last_ema20 > last_ema50, "rsi": last_rsi}


# ─── SUPPORT / RESISTANCE ────────────────────────────────

def find_support_resistance(df: pd.DataFrame, window: int = 20) -> dict:
    high = df["High"]
    low = df["Low"]
    close_val = float(df["Close"].iloc[-1])

    supports = []
    resistances = []

    for i in range(window, len(df) - window):
        if low.iloc[i] == low.iloc[i-window:i+window+1].min():
            supports.append(float(low.iloc[i]))
        if high.iloc[i] == high.iloc[i-window:i+window+1].max():
            resistances.append(float(high.iloc[i]))

    supports_below = [s for s in supports if s < close_val]
    resistances_above = [r for r in resistances if r > close_val]

    nearest_support = max(supports_below) if supports_below else close_val * 0.95
    nearest_resistance = min(resistances_above) if resistances_above else close_val * 1.05

    dist_to_support = (close_val - nearest_support) / close_val * 100
    dist_to_resistance = (nearest_resistance - close_val) / close_val * 100

    return {
        "nearest_support": nearest_support,
        "nearest_resistance": nearest_resistance,
        "dist_to_support_pct": dist_to_support,
        "dist_to_resistance_pct": dist_to_resistance,
    }


# ─── FIBONACCI ────────────────────────────────────────────

def compute_fibonacci(df: pd.DataFrame, lookback: int = 120) -> dict:
    subset = df.tail(lookback)
    high = float(subset["High"].max())
    low = float(subset["Low"].min())
    close_val = float(df["Close"].iloc[-1])
    diff = high - low

    levels = {
        "0.0": high,
        "0.236": high - diff * 0.236,
        "0.382": high - diff * 0.382,
        "0.500": high - diff * 0.500,
        "0.618": high - diff * 0.618,
        "0.786": high - diff * 0.786,
        "1.0": low,
    }

    zone = "below_100"
    for level_name, level_val in levels.items():
        if close_val >= level_val:
            zone = level_name
            break

    return {"levels": levels, "zone": zone, "close": close_val}


# ─── SQUEEZE MOMENTUM ────────────────────────────────────

def compute_squeeze(df: pd.DataFrame) -> dict:
    close = df["Close"]
    high = df["High"]
    low = df["Low"]

    bb_mid = close.rolling(20).mean()
    bb_std = close.rolling(20).std()
    bb_upper = bb_mid + 2 * bb_std
    bb_lower = bb_mid - 2 * bb_std

    atr = AverageTrueRange(high, low, close, window=20).average_true_range()
    kc_upper = bb_mid + 1.5 * atr
    kc_lower = bb_mid - 1.5 * atr

    squeeze_on = (float(bb_lower.iloc[-1]) > float(kc_lower.iloc[-1])) and \
                 (float(bb_upper.iloc[-1]) < float(kc_upper.iloc[-1]))

    mom = close - bb_mid
    last_mom = float(mom.iloc[-1])
    prev_mom = float(mom.iloc[-2]) if len(mom) > 1 else 0

    if squeeze_on:
        state = "squeeze"
    elif last_mom > 0 and last_mom > prev_mom:
        state = "firing_up"
    elif last_mom < 0 and last_mom < prev_mom:
        state = "firing_down"
    else:
        state = "neutral"

    return {"state": state, "squeeze_on": squeeze_on, "momentum": last_mom}


# ─── STOCHASTIC RSI ──────────────────────────────────────

def compute_stoch_rsi(df: pd.DataFrame) -> dict:
    stoch = StochRSIIndicator(df["Close"], window=14, smooth1=3, smooth2=3)
    k = stoch.stochrsi_k()
    d = stoch.stochrsi_d()

    last_k = safe_float(k.iloc[-1], 0.5) * 100
    last_d = safe_float(d.iloc[-1], 0.5) * 100
    prev_k = safe_float(k.iloc[-2], 0.5) * 100 if len(k) > 1 else 50
    prev_d = safe_float(d.iloc[-2], 0.5) * 100 if len(d) > 1 else 50

    cross_up = prev_k < prev_d and last_k > last_d
    cross_down = prev_k > prev_d and last_k < last_d

    return {"k": last_k, "d": last_d, "cross_up": cross_up, "cross_down": cross_down}


# ─── OBV ──────────────────────────────────────────────────

def compute_obv(df: pd.DataFrame) -> dict:
    close = df["Close"].values
    volume = df["Volume"].values
    n = len(df)

    obv = np.zeros(n)
    for i in range(1, n):
        if close[i] > close[i-1]:
            obv[i] = obv[i-1] + volume[i]
        elif close[i] < close[i-1]:
            obv[i] = obv[i-1] - volume[i]
        else:
            obv[i] = obv[i-1]

    obv_series = pd.Series(obv, index=df.index)
    obv_ema = obv_series.ewm(span=20).mean()

    last_obv = float(obv_series.iloc[-1])
    last_obv_ema = float(obv_ema.iloc[-1])

    price_up = close[-1] > close[-20] if n > 20 else True
    obv_up = obv[-1] > obv[-20] if n > 20 else True

    if price_up and obv_up:
        trend = "confirm_bull"
    elif not price_up and not obv_up:
        trend = "confirm_bear"
    elif not price_up and obv_up:
        trend = "hidden_bull"
    else:
        trend = "hidden_bear"

    return {"obv": last_obv, "obv_ema": last_obv_ema, "above_ema": last_obv > last_obv_ema, "trend": trend}


# ─── VOLUME PROFILE ──────────────────────────────────────

def compute_volume_profile(df: pd.DataFrame, bins: int = 50) -> dict:
    subset = df.tail(60)
    if len(subset) < 10:
        close_val = float(df["Close"].iloc[-1])
        return {"poc": close_val, "value_area_low": close_val * 0.95,
                "value_area_high": close_val * 1.05, "close_near_poc": False}

    price_min = float(subset["Low"].min())
    price_max = float(subset["High"].max())
    if price_max <= price_min:
        close_val = float(df["Close"].iloc[-1])
        return {"poc": close_val, "value_area_low": close_val * 0.95,
                "value_area_high": close_val * 1.05, "close_near_poc": False}

    price_range = np.linspace(price_min, price_max, bins)
    vol_at_price = np.zeros(bins - 1)

    for _, row in subset.iterrows():
        mask = (price_range[:-1] >= row["Low"]) & (price_range[:-1] <= row["High"])
        cnt = mask.sum()
        if cnt > 0:
            vol_at_price[mask] += row["Volume"] / cnt

    poc_idx = int(np.argmax(vol_at_price))
    poc_price = (price_range[poc_idx] + price_range[poc_idx + 1]) / 2

    total_vol = vol_at_price.sum()
    sorted_idx = np.argsort(vol_at_price)[::-1]
    cumsum = 0.0
    va_indices = []
    for idx in sorted_idx:
        cumsum += vol_at_price[idx]
        va_indices.append(idx)
        if cumsum >= total_vol * 0.7:
            break

    val_idx = min(va_indices)
    vah_idx = max(va_indices)

    close_val = float(df["Close"].iloc[-1])
    return {
        "poc": poc_price,
        "value_area_low": price_range[val_idx],
        "value_area_high": price_range[vah_idx],
        "close_near_poc": abs(close_val - poc_price) / poc_price < 0.02,
    }


# ─── FAIR VALUE GAP ──────────────────────────────────────

def detect_fair_value_gaps(df: pd.DataFrame, lookback: int = 10) -> dict:
    fvg_bull = 0
    fvg_bear = 0
    subset = df.tail(lookback + 2)
    if len(subset) < 3:
        return {"bullish_fvg": 0, "bearish_fvg": 0, "signal": "none"}

    for i in range(2, len(subset)):
        if subset["Low"].iloc[i] > subset["High"].iloc[i-2]:
            fvg_bull += 1
        if subset["High"].iloc[i] < subset["Low"].iloc[i-2]:
            fvg_bear += 1

    signal = "none"
    if fvg_bull > fvg_bear:
        signal = "bullish"
    elif fvg_bear > fvg_bull:
        signal = "bearish"

    return {"bullish_fvg": fvg_bull, "bearish_fvg": fvg_bear, "signal": signal}


# ─── SEZONSELLİK ─────────────────────────────────────────

def compute_seasonality(df: pd.DataFrame) -> dict:
    if len(df) < 252:
        return {"current_month_avg": 0, "bullish_months": 0, "seasonal_signal": "neutral"}

    df_m = df["Close"].resample('ME').last().pct_change() * 100
    monthly_avg = df_m.groupby(df_m.index.month).mean()

    current_month = datetime.now().month
    current_month_avg = float(monthly_avg.get(current_month, 0))
    bullish_months = int((monthly_avg > 0).sum())

    if current_month_avg > 1.5:
        signal = "bullish"
    elif current_month_avg < -1.5:
        signal = "bearish"
    else:
        signal = "neutral"

    return {"current_month_avg": current_month_avg, "bullish_months": bullish_months, "seasonal_signal": signal}


# ─── VOLATİLİTE REJİMİ ───────────────────────────────────

def detect_volatility_regime(df: pd.DataFrame) -> dict:
    if "ATR" not in df.columns or len(df) < 60:
        return {"regime": "normal", "atr_percentile": 50, "expanding": False}

    current_atr = float(df["ATR"].iloc[-1])
    atr_60 = df["ATR"].tail(60)
    percentile = float((atr_60 < current_atr).mean() * 100)

    atr_5 = float(df["ATR"].tail(5).mean())
    atr_20 = float(df["ATR"].tail(20).mean())
    expanding = atr_5 > atr_20

    if percentile > 80:
        regime = "high"
    elif percentile < 20:
        regime = "low"
    else:
        regime = "normal"

    return {"regime": regime, "atr_percentile": percentile, "expanding": expanding}


# ─── RRG QUADRANT ─────────────────────────────────────────

def compute_rrg_quadrant(df: pd.DataFrame, ticker: str, period: str) -> dict:
    try:
        if "RS" not in df.columns or len(df) < 30:
            return {"quadrant": "unknown", "rs_ratio": 1.0, "rs_momentum": 0.0}

        rs = df["RS"]
        rs_ratio = float(rs.iloc[-1])
        rs_momentum = float(rs.iloc[-1] - rs.iloc[-10]) if len(rs) > 10 else 0.0

        if rs_ratio > 1.0 and rs_momentum > 0:
            quadrant = "leading"
        elif rs_ratio > 1.0 and rs_momentum <= 0:
            quadrant = "weakening"
        elif rs_ratio <= 1.0 and rs_momentum < 0:
            quadrant = "lagging"
        else:
            quadrant = "improving"

        return {"quadrant": quadrant, "rs_ratio": round(rs_ratio, 4), "rs_momentum": round(rs_momentum, 4)}
    except Exception:
        return {"quadrant": "unknown", "rs_ratio": 1.0, "rs_momentum": 0.0}


# ─── KELLY CRITERION ─────────────────────────────────────

def compute_kelly(win_rate: float, avg_win: float, avg_loss: float) -> dict:
    if avg_loss == 0 or win_rate == 0:
        return {"kelly_pct": 0, "half_kelly": 0}
    w = win_rate / 100.0
    r = abs(avg_win / avg_loss) if avg_loss != 0 else 1.0
    kelly = w - ((1 - w) / r)
    kelly = max(0, min(kelly, 1.0))
    return {"kelly_pct": kelly * 100, "half_kelly": kelly * 50}