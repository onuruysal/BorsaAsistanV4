"""Sabitler, renkler, ağırlıklar"""
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_RESULTS_DIR = os.path.join(SCRIPT_DIR, "json_results")
os.makedirs(JSON_RESULTS_DIR, exist_ok=True)

# Renkler
BG     = "#0d0f14"
PANEL  = "#131720"
BORDER = "#1e2436"
GREEN  = "#00e676"
RED    = "#ff3d57"
YELLOW = "#ffc107"
BLUE   = "#4fc3f7"
PURPLE = "#ce93d8"
WHITE  = "#e8ecf0"
GRAY   = "#4a5568"
LGRAY  = "#6b7280"

# Sabitler
CACHE_MAX_AGE_DAYS = 7
BATCH_DELAY_SEC    = 0.5

VERDICT_PRIORITY = {
    "🚀 GÜÇLÜ ALIM" : 1,
    "📈 ALIM"        : 2,
    "⏳ BEKLE / NÖTR": 3,
    "📉 SATIM"       : 4,
    "🔻 GÜÇLÜ SATIM" : 5,
    "ERROR"          : 9,
    "Yetersiz Veri"  : 8,
}

# Indicator Groups (Correlation Weighting)
INDICATOR_GROUPS = {
    "trend":      ["EMA Trend", "EMA200", "MACD", "Ichimoku", "Haftalık Trend"],
    "momentum":   ["RSI", "StochRSI", "ADX", "Squeeze"],
    "volume":     ["Hacim", "OBV", "VWAP"],
    "reversion":  ["Bollinger", "Z-Score", "RSI Diverg.", "MACD Diverg."],
    "structure":  ["Destek", "Direnç", "S/R", "Fibonacci", "Vol.Profile", "FVG"],
    "fundamental":["Değerleme", "Finansal", "Analist", "Insider"],
    "context":    ["Piyasa Rejimi", "Sezonsellik", "Volatilite", "RS", "Mum"],
    "ml":         ["ML Model"],
}

MAX_GROUP_SCORE = {
    "trend": 6,
    "momentum": 5,
    "volume": 4,
    "reversion": 5,
    "structure": 4,
    "fundamental": 5,
    "context": 4,
    "ml": 2,
}

# Dynamic Scoring Weights
REGIME_WEIGHTS = {
    "trend": {
        "trend": 1.5, "momentum": 1.3, "volume": 1.0,
        "reversion": 0.4, "structure": 0.8, "fundamental": 1.0, "context": 1.0, "ml": 1.0,
    },
    "range": {
        "trend": 0.5, "momentum": 0.7, "volume": 1.0,
        "reversion": 1.5, "structure": 1.5, "fundamental": 1.0, "context": 1.0, "ml": 0.8,
    },
    "volatile": {
        "trend": 0.7, "momentum": 0.8, "volume": 1.2,
        "reversion": 0.6, "structure": 1.0, "fundamental": 0.8, "context": 1.2, "ml": 0.7,
    },
    "neutral": {
        "trend": 1.0, "momentum": 1.0, "volume": 1.0,
        "reversion": 1.0, "structure": 1.0, "fundamental": 1.0, "context": 1.0, "ml": 1.0,
    },
}