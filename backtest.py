"""Backtest motoru — generate_signal ile uyumlu (önceki gün sinyali, ertesi gün açılış)"""
import numpy as np
import pandas as pd

from utils import safe_float
from signals import generate_signal
from indicators import (
    compute_weekly_trend,
    detect_volatility_regime,
    compute_seasonality,
    detect_market_regime_advanced,
)


def _signal_at(df: pd.DataFrame, end_idx: int, regime_ctx: dict) -> dict:
    """0..end_idx aralığında kapanışa göre skor (look-ahead yok)."""
    slice_df = df.iloc[: end_idx + 1]
    if len(slice_df) < 50:
        return {"score": 0}
    return generate_signal(
        slice_df,
        None,
        is_backtest=True,
        market_regime=regime_ctx,
        weekly_trend=compute_weekly_trend(slice_df),
        seasonality=compute_seasonality(slice_df),
        vol_regime=detect_volatility_regime(slice_df),
    )


def run_backtest(df: pd.DataFrame, period: str = "5y") -> dict:
    empty = {
        "total_return": 0.0,
        "total_trades": 0,
        "win_rate": 0.0,
        "max_drawdown": 0.0,
        "avg_win": 0.0,
        "avg_loss": 0.0,
        "profit_factor": 0.0,
        "avg_bars_held": 0,
    }
    if len(df) < 201:
        return empty

    regime_ctx = detect_market_regime_advanced(df, period)
    capital = 10000.0
    position = 0.0
    entry_price = 0.0
    trailing_stop = 0.0
    entry_bar = 0
    trades = []
    bars_held = []
    equity = []

    df_r = df.copy()
    atr_s = df_r["ATR"].fillna(0)
    start = 200

    for i in range(start, len(df_r)):
        # Sinyal: dünkü (i-1) kapanışa göre
        sig = _signal_at(df_r, i - 1, regime_ctx)
        s = sig["score"]

        o_p = float(df_r.iloc[i]["Open"])
        c_p = float(df_r.iloc[i]["Close"])
        l_p = float(df_r.iloc[i]["Low"])
        h_p = float(df_r.iloc[i]["High"])
        atr_now = float(atr_s.iloc[i - 1])  # dünkü ATR (look-ahead yok)

        # ── POZİSYON YOKSA: GİRİŞ ──
        if position == 0:
            if s >= 5:
                position = capital / o_p
                entry_price = o_p
                trailing_stop = o_p - 2 * atr_now
                entry_bar = i
                capital = 0.0

        # ── POZİSYON VARSA: ÇIKIŞ KONTROLÜ ──
        else:
            # Trailing stop güncelle (dünkü High bazlı — bugünkü değil)
            prev_high = float(df_r.iloc[i - 1]["High"])
            new_stop = prev_high - 2 * atr_now
            if new_stop > trailing_stop:
                trailing_stop = new_stop

            # Stop kontrolü: gün içi Low stop'a değdiyse
            exit_price = 0.0
            if l_p <= trailing_stop:
                exit_price = trailing_stop  # stop seviyesinde çıkış (slippage yok varsayımı)
            elif s <= -5:
                exit_price = o_p  # sinyal bazlı çıkış: bugünkü Open

            if exit_price > 0:
                pnl = position * (exit_price - entry_price)
                trades.append(pnl)
                bars_held.append(i - entry_bar)
                capital = position * exit_price
                position = 0.0
                trailing_stop = 0.0

        # Equity takibi
        equity.append(capital if position == 0 else position * c_p)

    # Açık pozisyon kapat
    if position > 0:
        lp = float(df_r.iloc[-1]["Close"])
        pnl = position * (lp - entry_price)
        trades.append(pnl)
        bars_held.append(len(df_r) - 1 - entry_bar)
        capital = position * lp

    # İstatistikler
    total_return = ((capital - 10000) / 10000) * 100
    wins = [t for t in trades if t > 0]
    losses = [t for t in trades if t <= 0]
    win_rate = (len(wins) / len(trades) * 100) if trades else 0.0
    avg_win = float(np.mean(wins)) if wins else 0.0
    avg_loss = abs(float(np.mean(losses))) if losses else 0.0
    profit_factor = (sum(wins) / abs(sum(losses))) if losses and sum(losses) != 0 else 0.0
    avg_bars = int(np.mean(bars_held)) if bars_held else 0

    es = pd.Series(equity if equity else [10000.0])
    max_dd = float(((es.cummax() - es) / es.cummax().replace(0, np.nan) * 100).max())

    return {
        "total_return": round(total_return, 2),
        "total_trades": len(trades),
        "win_rate": round(win_rate, 1),
        "max_drawdown": round(max_dd, 2),
        "avg_win": round(avg_win, 2),
        "avg_loss": round(avg_loss, 2),
        "profit_factor": round(profit_factor, 2),
        "avg_bars_held": avg_bars,
    }