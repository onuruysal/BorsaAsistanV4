"""Temel metrikler — değerleme, analist, insider, finansal sağlık"""
import pandas as pd
import yfinance as yf
import urllib.request
import re
from datetime import datetime, timedelta

from utils import safe_float, safe_int, logger

def get_ticker_object(ticker: str):
    """Tek seferlik Ticker nesnesi ve info cache."""
    stock = yf.Ticker(ticker)
    return stock, get_yfinance_info(ticker, stock)


def _info_float(info: dict, *keys: str):
    """info sözlüğünden ilk geçerli pozitif float."""
    if not info:
        return None
    for key in keys:
        val = info.get(key)
        if val is None or val in ("", "-", "N/A", "None"):
            continue
        try:
            num = float(val)
            if num > 0:
                return num
        except (TypeError, ValueError):
            continue
    return None


def get_yfinance_info(ticker: str, stock=None) -> dict:
    """yfinance .info — boş dönerse EPS/fiyat ile PE tamamlanır."""
    if stock is None:
        stock = yf.Ticker(ticker)
    info = {}
    try:
        raw = stock.info
        info = dict(raw) if raw else {}
    except Exception as e:
        logger.warning(f"  ⚠️  yfinance info ({ticker}): {e}")

  # Bazı ortamlarda info={} gelir; alternatif anahtarlar
    if not _info_float(info, "trailingPE", "forwardPE"):
        try:
            for key in ("trailingPE", "forwardPE", "enterpriseToEbitda",
                        "enterpriseValue", "ebitda", "priceToBook"):
                val = getattr(stock, key, None)
                if val is not None:
                    info[key] = val
        except Exception:
            pass

    if not _info_float(info, "trailingPE", "forwardPE"):
        price = _info_float(
            info, "currentPrice", "regularMarketPrice",
            "previousClose", "open",
        )
        eps = _info_float(
            info, "trailingEps", "epsTrailingTwelveMonths",
            "epsCurrentYear",
        )
        if price and eps:
            info.setdefault("trailingPE", price / eps)

    if not _info_float(info, "enterpriseToEbitda"):
        ev = _info_float(info, "enterpriseValue")
        ebitda = _info_float(info, "ebitda")
        if ev and ebitda:
            info.setdefault("enterpriseToEbitda", ev / ebitda)

    return info


def extract_valuation_metrics(ticker: str, stock=None, info: dict | None = None) -> dict:
    """F/K, EV/EBITDA, P/B — float veya None."""
    if stock is None:
        stock = yf.Ticker(ticker)
    if info is None:
        info = get_yfinance_info(ticker, stock)

    pe = _info_float(info, "trailingPE", "forwardPE")
    ev_ebitda = _info_float(info, "enterpriseToEbitda")
    if ev_ebitda is None:
        ev = _info_float(info, "enterpriseValue")
        ebitda = _info_float(info, "ebitda")
        if ev and ebitda:
            ev_ebitda = ev / ebitda

    pb = _info_float(info, "priceToBook")

    return {"pe": pe, "ev_ebitda": ev_ebitda, "pb": pb, "info": info}

def parse_tr_number(text: str) -> float:
    """Türkçe sayı formatını float'a çevir: 1.234,56 → 1234.56"""
    try:
        text = text.strip().replace(" ", "")
        if "," in text and "." in text:
            text = text.replace(".", "").replace(",", ".")
        elif "," in text:
            text = text.replace(",", ".")
        return float(text)
    except (ValueError, TypeError):
        return 0.0

def get_isyatirim_fundamentals(ticker: str) -> dict:
    """BIST temel verisi — birincil kaynak (F/K, FD/FAVÖK, PD/DD, yabancı/halka açıklık)."""
    result = {"fk": 0.0, "fd_favok": 0.0, "pddd": 0.0,
              "yabanci_orani": 0.0, "halka_aciklik": 0.0, "source": "isyatirim"}
    try:
        symbol = ticker.replace(".IS", "").replace(".E", "")
        url = f"https://www.isyatirim.com.tr/tr-tr/analiz/hisse/Sayfalar/sirket-karti.aspx?hisse={symbol}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        resp = urllib.request.urlopen(req, timeout=15)
        html = resp.read().decode("utf-8")

        # F/K
        m = re.search(r'<th>F/K</th>\s*<td>([^<]*)</td>', html)
        if m:
            val = m.group(1).strip()
            if val not in ("", "-", "A/D"):
                result["fk"] = parse_tr_number(val)

        # FD/FAVÖK
        m = re.search(r'<th>FD/FAV\u00d6K</th>\s*<td>([^<]*)</td>', html)
        if m:
            val = m.group(1).strip()
            if val not in ("", "-", "A/D"):
                result["fd_favok"] = parse_tr_number(val)

        # PD/DD
        m = re.search(r'<th>PD/DD</th>\s*<td>([^<]*)</td>', html)
        if m:
            val = m.group(1).strip()
            if val not in ("", "-", "A/D"):
                result["pddd"] = parse_tr_number(val)

        # Yabancı Oranı (%)
        m = re.search(r'Yabanc\u0131 Oran\u0131 \(%\)\s*</th>\s*<td>([^<]*)</td>', html)
        if m:
            result["yabanci_orani"] = parse_tr_number(m.group(1))

        # Halka Açıklık Oranı (%)
        m = re.search(r'Halka A\u00e7\u0131kl\u0131k Oran\u0131 \(%\)\s*</th>\s*<td>([^<]*)</td>', html)
        if m:
            result["halka_aciklik"] = parse_tr_number(m.group(1))

    except Exception as e:
        logger.warning(f"  ⚠️  IsYatırım hatası ({ticker}): {e}")

    return result


def get_pe_from_isyatirim(ticker: str) -> float:
    """Geriye uyumluluk: sadece F/K döner."""
    data = get_isyatirim_fundamentals(ticker)
    return data["fk"]


def get_advanced_metrics(ticker: str, df: pd.DataFrame, skip_yfinance: bool = False) -> dict:
    metrics = {
        "pe_ratio": "Veri Yok", "sector_pe": "Veri Yok",
        "ev_ebitda": "Veri Yok", "pddd": "Veri Yok",
        "div_yield": 0.0, "ath_period": 0.0, "dist_to_ath": 0.0,
        "yabanci_orani": 0.0, "halka_aciklik": 0.0,
        "valuation_status": "Dengeli / Sektörel Paralel",
    }
    try:
        # ── IsYatırım'dan F/K, FD/FAVÖK, PD/DD, Yabancı, Halka Açıklık ──
        isy = get_isyatirim_fundamentals(ticker)
        metrics["yabanci_orani"] = isy["yabanci_orani"]
        metrics["halka_aciklik"] = isy["halka_aciklik"]

        pe = None
        if isy["fk"] > 0:
            pe = isy["fk"]
            metrics["pe_ratio"] = f"{pe:.2f}"

        ev_ebitda_val = None
        if isy["fd_favok"] > 0:
            ev_ebitda_val = isy["fd_favok"]
            metrics["ev_ebitda"] = f"{ev_ebitda_val:.2f}"

        pddd_val = None
        if isy["pddd"] > 0:
            pddd_val = isy["pddd"]
            metrics["pddd"] = f"{pddd_val:.2f}"

        # yfinance sadece full analiz modda
        info = {}
        if not skip_yfinance:
            stock = yf.Ticker(ticker)
            fast_info = stock.fast_info
            div = getattr(fast_info, "dividend_yield", None)
            if div and div > 0:
                metrics["div_yield"] = div * 100
            else:
                try:
                    dh = stock.dividends
                    if not dh.empty:
                        yd = dh[dh.index.year == (datetime.now().year - 1)]
                        if not yd.empty:
                            lc = float(df["Close"].iloc[-1])
                            if lc > 0:
                                metrics["div_yield"] = (yd.sum() / lc) * 100
                except Exception:
                    pass

            info = get_yfinance_info(ticker, stock)
            yf_vals = extract_valuation_metrics(ticker, stock, info)

            if not pe and yf_vals["pe"]:
                pe = yf_vals["pe"]
                metrics["pe_ratio"] = f"{pe:.2f}"

            if not ev_ebitda_val and yf_vals["ev_ebitda"]:
                ev_ebitda_val = yf_vals["ev_ebitda"]
                metrics["ev_ebitda"] = f"{ev_ebitda_val:.2f}"

            if not pddd_val and yf_vals["pb"]:
                pddd_val = yf_vals["pb"]
                metrics["pddd"] = f"{pddd_val:.2f}"

        sector_pe = info.get("sectorTrailingPE")
        if sector_pe:
            metrics["sector_pe"] = f"{sector_pe:.2f}"

        # Değerleme skoru
        cheap, expensive = 0, 0
        if pe:
            if sector_pe and sector_pe > 0:
                r = pe / sector_pe
                if r < 0.85: cheap += 1
                elif r > 1.30: expensive += 1
            else:
                if pe < 8: cheap += 1
                elif pe > 25: expensive += 1

        if ev_ebitda_val:
            ss = info.get("sector", "").lower()
            if "financial" in ss or "bank" in ss:
                metrics["ev_ebitda"] = "N/A (Finans)"
            else:
                if ev_ebitda_val < 7: cheap += 1
                elif ev_ebitda_val > 15: expensive += 1

        if pddd_val:
            if pddd_val < 1.0: cheap += 1
            elif pddd_val > 4.0: expensive += 1

        if cheap >= 2: metrics["valuation_status"] = "Çok Ucuz / İskontolu"
        elif cheap == 1 and expensive == 0: metrics["valuation_status"] = "Kısmen Ucuz"
        elif expensive >= 2: metrics["valuation_status"] = "Çok Pahalı / Primli"
        elif expensive == 1 and cheap == 0: metrics["valuation_status"] = "Kısmen Pahalı"

    except Exception as e:
        logger.warning(f"  ⚠️  Metrik hatası ({ticker}): {e}")

    try:
        lc = float(df["Close"].iloc[-1])
        ph = float(df["High"].max())
        metrics["ath_period"] = ph
        if ph > 0:
            metrics["dist_to_ath"] = ((ph - lc) / ph) * 100
    except Exception:
        pass
    return metrics

def get_analyst_consensus(ticker: str, stock=None, info=None) -> dict:
    result = {"target_mean": 0, "target_low": 0, "target_high": 0,
              "recommendation": "none", "num_analysts": 0, "upside_pct": 0}
    try:
        if stock is None:
            stock = yf.Ticker(ticker)
        if info is None:
            info = stock.info

        target_mean = info.get("targetMeanPrice", 0)
        target_low = info.get("targetLowPrice", 0)
        target_high = info.get("targetHighPrice", 0)
        current = info.get("currentPrice") or info.get("regularMarketPrice", 0)
        rec = info.get("recommendationKey", "none")
        num = info.get("numberOfAnalystOpinions", 0)

        result["target_mean"] = target_mean or 0
        result["target_low"] = target_low or 0
        result["target_high"] = target_high or 0
        result["recommendation"] = rec
        result["num_analysts"] = num or 0

        if current and target_mean and current > 0:
            result["upside_pct"] = ((target_mean - current) / current) * 100
    except Exception:
        pass
    return result


def get_insider_activity(ticker: str, stock=None) -> dict:
    result = {"net_action": "neutral", "buy_count": 0, "sell_count": 0, "net_shares": 0}
    try:
        if stock is None:
            stock = yf.Ticker(ticker)
        insiders = stock.insider_transactions

        if insiders is None or insiders.empty:
            return result

        cutoff = datetime.now() - timedelta(days=90)
        if 'Start Date' in insiders.columns:
            insiders['Start Date'] = pd.to_datetime(insiders['Start Date'], errors='coerce')
            recent = insiders[insiders['Start Date'] >= cutoff]
        else:
            recent = insiders.head(20)

        if recent.empty:
            return result

        buys, sells, net_shares = 0, 0, 0
        for _, row in recent.iterrows():
            text = str(row.get('Text', '') or row.get('Transaction', '')).lower()
            shares = safe_int(row.get('Shares', 0))
            if 'purchase' in text or 'buy' in text or 'acquisition' in text:
                buys += 1
                net_shares += shares
            elif 'sale' in text or 'sell' in text or 'disposition' in text:
                sells += 1
                net_shares -= shares

        result["buy_count"] = buys
        result["sell_count"] = sells
        result["net_shares"] = net_shares
        if buys > sells + 1:
            result["net_action"] = "buying"
        elif sells > buys + 1:
            result["net_action"] = "selling"
    except Exception:
        pass
    return result


def get_financial_health(ticker: str, stock=None) -> dict:
    result = {"revenue_growth": 0, "debt_to_equity": 0, "fcf": 0,
              "fcf_positive": False, "margin_trend": "stable"}
    try:
        if stock is None:
            stock = yf.Ticker(ticker)

        fin = stock.quarterly_financials
        if fin is not None and not fin.empty and 'Total Revenue' in fin.index:
            rev = fin.loc['Total Revenue']
            if len(rev) >= 4:
                latest = float(rev.iloc[0])
                year_ago = float(rev.iloc[3])
                if year_ago > 0:
                    result["revenue_growth"] = ((latest - year_ago) / year_ago) * 100

        bs = stock.balance_sheet
        if bs is not None and not bs.empty:
            total_debt = 0
            equity = 0
            if 'Total Debt' in bs.index:
                total_debt = safe_float(bs.loc['Total Debt'].iloc[0])
            elif 'Long Term Debt' in bs.index:
                total_debt = safe_float(bs.loc['Long Term Debt'].iloc[0])
            if 'Stockholders Equity' in bs.index:
                equity = safe_float(bs.loc['Stockholders Equity'].iloc[0])
            elif 'Total Stockholder Equity' in bs.index:
                equity = safe_float(bs.loc['Total Stockholder Equity'].iloc[0])
            if equity > 0:
                result["debt_to_equity"] = total_debt / equity

        cf = stock.cashflow
        if cf is not None and not cf.empty:
            if 'Free Cash Flow' in cf.index:
                fcf_val = safe_float(cf.loc['Free Cash Flow'].iloc[0])
                result["fcf"] = fcf_val
                result["fcf_positive"] = fcf_val > 0
            elif 'Operating Cash Flow' in cf.index and 'Capital Expenditure' in cf.index:
                ocf = safe_float(cf.loc['Operating Cash Flow'].iloc[0])
                capex = safe_float(cf.loc['Capital Expenditure'].iloc[0])
                fcf_val = ocf + capex
                result["fcf"] = fcf_val
                result["fcf_positive"] = fcf_val > 0

        if fin is not None and 'Net Income' in fin.index and 'Total Revenue' in fin.index:
            ni = fin.loc['Net Income']
            rv = fin.loc['Total Revenue']
            if len(ni) >= 4 and len(rv) >= 4:
                margin_now = float(ni.iloc[0]) / float(rv.iloc[0]) if float(rv.iloc[0]) != 0 else 0
                margin_old = float(ni.iloc[3]) / float(rv.iloc[3]) if float(rv.iloc[3]) != 0 else 0
                if margin_now > margin_old * 1.1:
                    result["margin_trend"] = "expanding"
                elif margin_now < margin_old * 0.9:
                    result["margin_trend"] = "shrinking"
    except Exception:
        pass
    return result