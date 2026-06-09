"""Grafik çizimi"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch
import mplfinance as mpf
from datetime import datetime

from config import (SCRIPT_DIR, BG, PANEL, BORDER, GREEN, RED, YELLOW,
                    BLUE, PURPLE, WHITE, GRAY, LGRAY)
from utils import safe_float, logger


def plot_analysis(df: pd.DataFrame, ticker: str,
                  signal: dict, f_metrics: dict, bt: dict,
                  market_regime: dict = None, probability: dict = None):

    plt.rcParams.update({
        "font.family"    : "sans-serif",
        "font.sans-serif": ["Segoe UI Emoji", "Segoe UI", "Arial", "DejaVu Sans"],
        "font.size"      : 10,
    })

    required_cols = ["EMA20", "EMA50", "EMA200", "MACD", "MACD_sig",
                     "MACD_hist", "RSI", "BB_upper", "BB_lower",
                     "Vol_MA20", "ATR", "Ichi_SpanA", "Ichi_SpanB",
                     "ADX", "VWAP"]
    plot_df = df.dropna(subset=required_cols).tail(120).copy()

    if len(plot_df) < 10:
        logger.warning("Grafik için yeterli temiz veri yok.")
        return

    n = len(plot_df)

    target_price = signal.get("target", 0)
    denom        = signal["close"] - signal["stop_loss"]
    rr_ratio     = (target_price - signal["close"]) / denom if denom != 0 else 0.0
    confidence   = min(abs(signal["score"]) / signal["max_score"] * 100, 100)

    mc    = mpf.make_marketcolors(up=GREEN, down=RED,
                                  edge="inherit", wick="inherit", volume="inherit")
    style = mpf.make_mpf_style(
        marketcolors=mc, facecolor=BG, edgecolor=BORDER, figcolor=BG,
        gridcolor="#1e2436", gridstyle="--",
        rc={"axes.labelcolor": WHITE, "xtick.color": LGRAY, "ytick.color": LGRAY})

    fig = plt.figure(figsize=(24, 14), facecolor=BG)
    gs  = gridspec.GridSpec(
        5, 4, figure=fig,
        width_ratios=[4, 4, 1.8, 1.8],
        height_ratios=[4, 1.2, 1.2, 1.1, 1.1],
        hspace=0.12, wspace=0.10)

    ax1 = fig.add_subplot(gs[:2, :2])
    ax1.set_facecolor(BG)

    apds = [
        mpf.make_addplot(plot_df["EMA20"],      ax=ax1, color=YELLOW, width=1.0),
        mpf.make_addplot(plot_df["EMA50"],      ax=ax1, color=BLUE,   width=1.0),
        mpf.make_addplot(plot_df["EMA200"],     ax=ax1, color=RED,    width=1.2),
        mpf.make_addplot(plot_df["VWAP"],       ax=ax1, color=PURPLE, width=1.0, linestyle="dashdot"),
        mpf.make_addplot(plot_df["Ichi_SpanA"], ax=ax1, color=GREEN,  width=0.6, alpha=0.4),
        mpf.make_addplot(plot_df["Ichi_SpanB"], ax=ax1, color=RED,    width=0.6, alpha=0.4),
    ]

    mpf.plot(plot_df, type="candle", style=style, ax=ax1,
             volume=False, addplot=apds, datetime_format="%d %b", xrotation=0)

    ax1.set_facecolor(BG)
    x = np.arange(n)

    span_a_vals = plot_df["Ichi_SpanA"].values
    span_b_vals = plot_df["Ichi_SpanB"].values
    ax1.fill_between(x, span_a_vals, span_b_vals,
        where=span_a_vals >= span_b_vals, color=GREEN, alpha=0.06, interpolate=True)
    ax1.fill_between(x, span_a_vals, span_b_vals,
        where=span_a_vals < span_b_vals, color=RED, alpha=0.06, interpolate=True)

    bullish = (plot_df["EMA20"].values > plot_df["EMA50"].values)
    y_lo = float(plot_df["Low"].min())
    y_hi = float(plot_df["High"].max())
    y_hi = max(y_hi, target_price, signal["close"])
    y_lo = min(y_lo, signal["stop_loss"])
    margin = (y_hi - y_lo) * 0.05
    ax1.set_ylim(y_lo - margin, y_hi + margin)

    ax1.fill_between(x, y_lo - margin, y_hi + margin, where=bullish, color=GREEN, alpha=0.03)
    ax1.fill_between(x, y_lo - margin, y_hi + margin, where=~bullish, color=RED, alpha=0.03)

    ax1.axhline(signal["stop_loss"], color="#ff9800", linestyle=":", linewidth=1.2)
    ax1.text(n - 1, signal["stop_loss"], f"  SL {signal['stop_loss']:.2f}",
             color="#ff9800", fontsize=9, va="bottom", ha="left", clip_on=True)

    ax1.axhline(target_price, color=GREEN, linestyle="--", linewidth=1)
    ax1.text(n - 1, target_price, f"  TARGET {target_price:.2f}",
             color=GREEN, fontsize=9, va="bottom", ha="left", clip_on=True)

    last_price = float(plot_df["Close"].iloc[-1])
    ax1.axhline(last_price, color=YELLOW, linestyle=":", alpha=0.4)
    ax1.text(n - 1, last_price, f"  {last_price:.2f}",
             color=WHITE, fontsize=10, va="bottom", ha="left", clip_on=True)

    n_ticks = min(6, n)
    tick_pos = [int(i * (n - 1) / (n_ticks - 1)) for i in range(n_ticks)]
    tick_lbl = [plot_df.index[i].strftime("%d %b '%y") for i in tick_pos]
    ax1.set_xticks(tick_pos)
    ax1.set_xticklabels(tick_lbl, color=LGRAY, fontsize=8)
    ax1.set_xlim(-1, n)

    regime_str = market_regime.get("regime", "?") if market_regime else "?"
    ax1.set_title(f"{ticker}  —  AI Trading Terminal v4.0  [{regime_str.upper()} MODE]",
                  color=WHITE, fontsize=15, loc="left", pad=8)

    legend_items = [
        plt.Line2D([0], [0], color=YELLOW, label="EMA20"),
        plt.Line2D([0], [0], color=BLUE,   label="EMA50"),
        plt.Line2D([0], [0], color=RED,    label="EMA200"),
        plt.Line2D([0], [0], color=PURPLE, linestyle="dashdot", label="VWAP"),
    ]
    ax1.legend(handles=legend_items, loc="upper left",
               facecolor=PANEL, edgecolor=BORDER, labelcolor=WHITE, fontsize=8)

    # HACİM
    ax_vol = fig.add_subplot(gs[2, :2])
    ax_vol.set_facecolor(BG)
    ax_vol.tick_params(colors=LGRAY)
    vol_colors = np.where(plot_df["Close"].values >= plot_df["Open"].values, GREEN, RED)
    ax_vol.bar(x, plot_df["Volume"].values, color=vol_colors, alpha=0.55, width=0.8)
    ax_vol.plot(x, plot_df["Vol_MA20"].values, color=YELLOW, linewidth=1)
    ax_vol.set_xlim(-1, n)
    ax_vol.set_xticks(tick_pos)
    ax_vol.set_xticklabels(tick_lbl, color=LGRAY, fontsize=8)
    ax_vol.set_title("Volume", color=WHITE, fontsize=9, loc="left")

    # MACD
    ax3 = fig.add_subplot(gs[3, :2])
    ax3.set_facecolor(BG)
    hist_colors = np.where(plot_df["MACD_hist"].values >= 0, GREEN, RED)
    ax3.bar(x, plot_df["MACD_hist"].values, color=hist_colors, alpha=0.7, width=0.8)
    ax3.plot(x, plot_df["MACD"].values, color=BLUE, linewidth=1, label="MACD")
    ax3.plot(x, plot_df["MACD_sig"].values, color=YELLOW, linewidth=1, label="Signal")
    ax3.axhline(0, color=LGRAY, linewidth=0.5)
    ax3.set_xlim(-1, n)
    ax3.set_xticks(tick_pos)
    ax3.set_xticklabels(tick_lbl, color=LGRAY, fontsize=8)
    ax3.set_title("MACD", color=WHITE, fontsize=9, loc="left")
    ax3.legend(loc="upper left", facecolor=PANEL, edgecolor=BORDER, labelcolor=WHITE, fontsize=7)

    # RSI
    ax4 = fig.add_subplot(gs[4, :2])
    ax4.set_facecolor(BG)
    ax4.plot(x, plot_df["RSI"].values, color=PURPLE, linewidth=1.5)
    ax4.axhline(70, color=RED, linestyle="--", alpha=0.4)
    ax4.axhline(30, color=GREEN, linestyle="--", alpha=0.4)
    ax4.axhline(50, color=LGRAY, linestyle=":", alpha=0.2)
    ax4.fill_between(x, plot_df["RSI"].values, 50,
                     where=plot_df["RSI"].values >= 50, color=GREEN, alpha=0.10)
    ax4.fill_between(x, plot_df["RSI"].values, 50,
                     where=plot_df["RSI"].values < 50, color=RED, alpha=0.10)
    ax4.set_ylim(0, 100)
    ax4.set_xlim(-1, n)
    ax4.set_xticks(tick_pos)
    ax4.set_xticklabels(tick_lbl, color=LGRAY, fontsize=8)
    ax4.set_title("RSI (14)", color=WHITE, fontsize=9, loc="left")

    # SAĞ DASHBOARD
    ax5 = fig.add_subplot(gs[:, 2:])
    ax5.set_facecolor(PANEL)
    ax5.axis("off")

    direction_lbl = "ALIŞ" if signal["score"] > 0 else ("SATIŞ" if signal["score"] < 0 else "NÖTR")
    ax5.text(0.5, 0.97, f"{signal['emoji']}  {signal['verdict']}",
             ha="center", color=signal["verdict_color"],
             fontsize=17, fontweight="bold", transform=ax5.transAxes)

    prob_str = ""
    if probability and probability.get("enough_data"):
        prob_str = f"  |  Tarihsel WR: %{probability['win_rate']:.0f} ({probability['sample_size']} trade)"

    ax5.text(0.5, 0.925,
             f"Güven: %{confidence:.0f} {direction_lbl}  |  Skor: {signal['score']:+d}/{signal['max_score']}{prob_str}",
             ha="center", color=LGRAY, fontsize=9, transform=ax5.transAxes)

    pe_str = str(f_metrics.get("pe_ratio", "—"))
    ev_str = str(f_metrics.get("ev_ebitda", "—"))

    cards = [
        ("Fiyat",       f"{signal['close']:.2f}"),
        ("F/K",         pe_str),
        ("EV/EBITDA",   ev_str),
        ("Stop Loss",   f"{signal['stop_loss']:.2f}"),
        ("Target",      f"{target_price:.2f}"),
        ("Risk/Ödül",   f"{rr_ratio:.2f}"),
        ("RSI",         f"{signal['rsi']:.1f}"),
        ("ADX",         f"{safe_float(df['ADX'].iloc[-1]):.0f}"),
        ("Z-Score",     f"{signal['z_score']:.2f}"),
        ("Rejim",       regime_str.upper()),
        ("Hurst",       f"{market_regime.get('hurst', 0.5):.3f}" if market_regime else "—"),
        ("Win Rate",    f"%{bt['win_rate']:.1f}"),
    ]

    y = 0.88
    for title, value in cards:
        box = FancyBboxPatch(
            (0.04, y - 0.033), 0.92, 0.048,
            boxstyle="round,pad=0.01",
            linewidth=1, edgecolor=BORDER, facecolor="#151b26",
            transform=ax5.transAxes, clip_on=False)
        ax5.add_patch(box)
        ax5.text(0.08, y, title,
                 color=LGRAY, fontsize=8, va="center", transform=ax5.transAxes)
        ax5.text(0.96, y, value,
                 color=WHITE, fontsize=9.5, va="center", ha="right",
                 fontweight="bold", transform=ax5.transAxes)
        y -= 0.052

    y -= 0.01
    ax5.text(0.04, y, "SİNYAL KIRILIMI",
             color=WHITE, fontsize=10, fontweight="bold", transform=ax5.transAxes)
    y -= 0.035

    for name, desc, color, pts in signal["details"]:
        if y < 0.10:
            break
        ax5.text(0.04, y, f"[{pts:+d}] {name}",
                 color=color, fontsize=8, fontweight="bold", transform=ax5.transAxes)
        y -= 0.022
        ax5.text(0.07, y, desc,
                 color=LGRAY, fontsize=7, transform=ax5.transAxes)
        y -= 0.030

    ax5.text(0.04, 0.07,
             f"Backtest: %{bt['total_return']:.2f} ({bt['total_trades']} işlem)",
             color=GREEN if bt["total_return"] > 0 else RED,
             fontsize=10, fontweight="bold", transform=ax5.transAxes)
    ax5.text(0.04, 0.04,
             f"Değerleme: {f_metrics.get('valuation_status', '—')}",
             color=LGRAY, fontsize=8.5, transform=ax5.transAxes)
             
    yab = f_metrics.get('yabanci_orani', 0)
    hak = f_metrics.get('halka_aciklik', 0)
    ax5.text(0.04, 0.01,
             f'Yabancı: %{yab:.1f}  |  Halka Açıklık: %{hak:.1f}',
             color=LGRAY, fontsize=8.5, transform=ax5.transAxes)

    archive_dir = os.path.join(SCRIPT_DIR, "Arsiv")
    os.makedirs(archive_dir, exist_ok=True)
    save_path = os.path.join(archive_dir,
        f"{datetime.now().strftime('%Y-%m-%d')}_{ticker}_terminal.png")
    plt.savefig(save_path, dpi=180, bbox_inches="tight", facecolor=BG)
    plt.close(fig)
    logger.info(f"Grafik kaydedildi: {save_path}")