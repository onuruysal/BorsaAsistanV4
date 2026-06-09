"""Veri çekme — TradingView (birincil) + yfinance (fallback)"""
import os
import pandas as pd
from datetime import datetime

from config import SCRIPT_DIR
from utils import logger, get_cache_dir, find_latest_cache


def get_tv_session():
    """TradingView bağlantısı (giriş yapmadan da çalışır)"""
    try:
        from tvDatafeed import TvDatafeed
        tv = TvDatafeed()  # Anonim — ücretsiz veri
        return tv
    except Exception:
        return None


def tv_interval(period: str):
    """Period → TradingView interval mapping"""
    from tvDatafeed import Interval
    # Tüm periyotlarda günlük mum çekiyoruz, bar sayısı değişiyor
    return Interval.in_daily


def tv_bars(period: str) -> int:
    """Period → kaç bar çekilecek"""
    mapping = {
        "3mo": 65,
        "6mo": 130,
        "1y": 252,
        "2y": 504,
        "5y": 1260,
        "10y": 2520,
    }
    return mapping.get(period, 1260)


def ticker_to_tv(ticker: str) -> tuple:
    """THYAO.IS → (THYAO, BIST)"""
    if ticker.endswith(".IS"):
        symbol = ticker.replace(".IS", "")
        exchange = "BIST"
    elif ticker.endswith(".E"):
        symbol = ticker.replace(".E", "")
        exchange = "BIST"
    else:
        symbol = ticker
        exchange = "BIST"
    return symbol, exchange


def fetch_data(ticker: str, period: str = "5y") -> pd.DataFrame:
    cache_dir = get_cache_dir()
    cache_path = os.path.join(cache_dir, f"{ticker}_{period}_{datetime.now().strftime('%Y%m%d_%H')}.pkl")

    # Cache kontrolü
    if os.path.exists(cache_path):
        logger.info(f"  📦  Cache: {ticker}")
        return pd.read_pickle(cache_path)

    # 1. TradingView'dan dene
    df = fetch_from_tradingview(ticker, period)

    # 2. Başarısızsa yfinance fallback
    if df is None or df.empty:
        df = fetch_from_yfinance(ticker, period)

    # 3. Hâlâ yoksa offline fallback
    if df is None or df.empty:
        fallback = find_latest_cache(ticker)
        if fallback:
            logger.info(f"  📦  Offline fallback: {os.path.basename(fallback)}")
            return pd.read_pickle(fallback)
        else:
            logger.error(f"  ❌  '{ticker}' veri yok.")
            return pd.DataFrame()

    # Cache kaydet
    df.to_pickle(cache_path)
    return df


def fetch_from_tradingview(ticker: str, period: str) -> pd.DataFrame:
    """TradingView'dan veri çek"""
    try:
        tv = get_tv_session()
        if tv is None:
            return pd.DataFrame()

        symbol, exchange = ticker_to_tv(ticker)
        n_bars = tv_bars(period)

        logger.info(f"  📺  TradingView: {symbol} ({exchange}, {n_bars} bar)")

        from tvDatafeed import Interval
        df = tv.get_hist(
            symbol=symbol,
            exchange=exchange,
            interval=Interval.in_daily,
            n_bars=n_bars,
        )

        if df is None or df.empty:
            return pd.DataFrame()

        # Kolon isimlerini standartlaştır
        df = df.rename(columns={
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume",
        })

        # Gereksiz kolonları sil
        keep = ["Open", "High", "Low", "Close", "Volume"]
        df = df[[c for c in keep if c in df.columns]]

        # Index DatetimeIndex olmalı
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)

        df = df.sort_index()
        return df

    except Exception as e:
        logger.warning(f"  ⚠  TradingView hatası ({ticker}): {e}")
        return pd.DataFrame()


def fetch_from_yfinance(ticker: str, period: str) -> pd.DataFrame:
    """yfinance fallback"""
    try:
        import yfinance as yf
        logger.info(f"  🌐  yfinance fallback: {ticker}")
        df = yf.download(ticker, period=period, auto_adjust=True, progress=False)
        if df.empty:
            return pd.DataFrame()
        df.columns = [c[0] if isinstance(c, tuple) else c for c in df.columns]
        return df
    except Exception as e:
        logger.warning(f"  ⚠  yfinance hatası ({ticker}): {e}")
        return pd.DataFrame()


def compute_relative_strength(df: pd.DataFrame, ticker: str, period: str) -> pd.Series:
    """XU100'e göre relative strength"""
    try:
        if "XU100" in ticker.upper() or "XU030" in ticker.upper():
            return pd.Series(1.0, index=df.index)

        xu100_df = fetch_data("XU100.IS", period=period)
        if xu100_df.empty:
            return pd.Series(1.0, index=df.index)

        common = df.index.intersection(xu100_df.index)
        if len(common) < 20:
            return pd.Series(1.0, index=df.index)

        stock_norm = df.loc[common, "Close"] / df.loc[common, "Close"].iloc[0]
        index_norm = xu100_df.loc[common, "Close"] / xu100_df.loc[common, "Close"].iloc[0]
        rs = stock_norm / index_norm
        return rs.reindex(df.index, method="ffill").fillna(1.0)
    except Exception:
        return pd.Series(1.0, index=df.index)