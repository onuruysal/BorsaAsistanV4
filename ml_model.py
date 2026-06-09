"""XGBoost ML Sinyal Modeli v2 — Ticker-aware Walk-Forward + Adaptive Labels"""
import os
import json
import hashlib
import numpy as np
import pandas as pd
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, f1_score
import joblib

from config import SCRIPT_DIR
from data import fetch_data
from indicators import compute_indicators
from utils import logger

MODEL_DIR = os.path.join(SCRIPT_DIR, "models")
MODEL_PATH = os.path.join(MODEL_DIR, "xgb_signal_v2.pkl")
META_PATH = os.path.join(MODEL_DIR, "model_meta_v2.json")
os.makedirs(MODEL_DIR, exist_ok=True)

LABEL_HORIZON = 10
WF_GAP = LABEL_HORIZON + 5  # Label sızıntısını önlemek için horizon + buffer
WF_N_SPLITS = 5
TICKER_HASH_BUCKETS = 32
MIN_SAMPLES_PER_TICKER = 200


def prepare_features(df: pd.DataFrame) -> pd.DataFrame:
    """İndikatörlerden feature matrix — düşük korelasyonlu set"""
    f = pd.DataFrame(index=df.index)

    # Momentum
    f["rsi"] = df["RSI"]
    f["macd_hist"] = df["MACD_hist"]
    f["adx"] = df["ADX"]
    f["di_diff"] = df["DI+"] - df["DI-"]

    # Mean reversion
    f["z_score"] = df["Z_Score"]
    f["bb_pos"] = (df["Close"] - df["BB_lower"]) / (df["BB_upper"] - df["BB_lower"]).replace(0, np.nan)

    # Trend (tek composite yerine ayrı)
    f["ema_stack"] = (
        (df["Close"] > df["EMA20"]).astype(int) +
        (df["Close"] > df["EMA50"]).astype(int) +
        (df["Close"] > df["EMA200"]).astype(int)
    )  # 0-3 arası trend gücü
    f["ema200_dist"] = (df["Close"] - df["EMA200"]) / df["Close"] * 100

    # Volume
    f["vol_ratio"] = df["Volume"] / df["Vol_MA20"].replace(0, np.nan)
    f["vwap_dist"] = (df["Close"] - df["VWAP"]) / df["Close"] * 100

    # Volatility
    f["atr_pct"] = df["ATR"] / df["Close"] * 100

    # Returns (multi-timeframe)
    f["ret_1d"] = df["Close"].pct_change(1) * 100
    f["ret_5d"] = df["Close"].pct_change(5) * 100
    f["ret_20d"] = df["Close"].pct_change(20) * 100

    # Momentum değişim hızı
    f["rsi_change_5d"] = df["RSI"].diff(5)
    f["adx_change_5d"] = df["ADX"].diff(5)

    # Binary
    f["macd_above_sig"] = (df["MACD"] > df["MACD_sig"]).astype(int)

    return f.dropna()


def _ticker_hash_features(ticker: str) -> dict:
    """Ticker'ı hash bucket'a kodla."""
    h = int(hashlib.md5(ticker.encode()).hexdigest(), 16)
    out = {}
    for i in range(TICKER_HASH_BUCKETS):
        out[f"ticker_h{i}"] = 1.0 if (h % TICKER_HASH_BUCKETS) == i else 0.0
    return out


def _add_ticker_features(frame: pd.DataFrame, ticker: str | None) -> pd.DataFrame:
    if not ticker:
        for i in range(TICKER_HASH_BUCKETS):
            frame[f"ticker_h{i}"] = 0.0
        return frame
    for k, v in _ticker_hash_features(ticker).items():
        frame[k] = v
    return frame


def _load_model_meta() -> dict:
    if not os.path.exists(META_PATH):
        return {}
    with open(META_PATH, encoding="utf-8") as f:
        return json.load(f)


def _align_to_training_columns(X: pd.DataFrame, feature_columns: list | None) -> pd.DataFrame:
    if not feature_columns:
        return X
    for col in feature_columns:
        if col not in X.columns:
            X[col] = 0.0
    return X[feature_columns]


def create_labels_adaptive(df: pd.DataFrame, horizon: int = LABEL_HORIZON) -> pd.Series:
    """
    Adaptive threshold: hissenin kendi volatilitesine göre etiket.
    threshold = median(ATR_pct * sqrt(horizon)) → hisse bazlı normalize.
    """
    atr_pct = (df["ATR"] / df["Close"] * 100).rolling(50).median()
    threshold = atr_pct * np.sqrt(horizon) * 0.5  # ~1 ATR hareket

    # Minimum %1.5, maximum %8
    threshold = threshold.clip(lower=1.5, upper=8.0)

    future_ret = (df["Close"].shift(-horizon) / df["Close"] - 1) * 100

    # 3 sınıf yerine 2 sınıf: threshold aşarsa 1, aksi 0
    labels = pd.Series(np.nan, index=df.index)
    labels[future_ret >= threshold] = 1
    labels[future_ret < threshold] = 0

    return labels


def _walk_forward_per_ticker(X: pd.DataFrame, y: pd.Series,
                              n_splits: int = WF_N_SPLITS,
                              gap: int = WF_GAP) -> list:
    """Tek ticker için zaman bazlı walk-forward split."""
    n = len(X)
    if n < MIN_SAMPLES_PER_TICKER:
        return []

    test_size = max(50, n // (n_splits + 2))
    splits = []
    train_end = max(100, n - (test_size + gap) * n_splits)

    while len(splits) < n_splits:
        test_start = train_end + gap
        test_end = test_start + test_size
        if test_end > n:
            break
        splits.append((list(range(0, train_end)), list(range(test_start, test_end))))
        train_end = test_end

    return splits


def train_model(tickers: list, period: str = "5y") -> dict:
    """Ticker-aware walk-forward eğitim."""
    ticker_data = {}
    all_X = []
    all_y = []
    used_tickers = []

    print(f"🤖 ML Eğitim v2 başlıyor: {len(tickers)} hisse\n")

    # ── 1. VERİ TOPLAMA ──
    for ticker in tickers:
        try:
            df = fetch_data(ticker, period)
            if df.empty or len(df) < 300:
                continue
            df = compute_indicators(df)
            features = prepare_features(df)
            labels = create_labels_adaptive(df).reindex(features.index)

            valid = features.dropna().index.intersection(labels.dropna().index)
            if len(valid) < MIN_SAMPLES_PER_TICKER:
                continue

            chunk_X = features.loc[valid].copy()
            chunk_X = _add_ticker_features(chunk_X, ticker)
            chunk_y = labels.loc[valid]

            ticker_data[ticker] = (chunk_X, chunk_y)
            all_X.append(chunk_X)
            all_y.append(chunk_y)
            used_tickers.append(ticker)
            buy_pct = chunk_y.mean() * 100
            print(f"  ✓ {ticker}: {len(valid)} örnek | Alım: %{buy_pct:.0f}")
        except Exception as e:
            print(f"  ✗ {ticker}: {e}")

    if not all_X:
        print("❌ Yeterli veri yok!")
        return {"status": "failed", "accuracy": 0}

    X_full = pd.concat(all_X)
    y_full = pd.concat(all_y)

    buy_ratio = y_full.mean()
    print(f"\n📊 Toplam: {len(X_full)} örnek | Alım: %{buy_ratio*100:.1f} | Diğer: %{(1-buy_ratio)*100:.1f}")

    # ── 2. TICKER-AWARE WALK-FORWARD CV ──
    print(f"\n🔄 Ticker-aware Walk-Forward CV ({WF_N_SPLITS} fold)...")

    fold_scores = []
    fold_precisions = []

    for fold_idx in range(WF_N_SPLITS):
        train_X_parts, train_y_parts = [], []
        test_X_parts, test_y_parts = [], []

        for ticker, (tX, ty) in ticker_data.items():
            splits = _walk_forward_per_ticker(tX, ty, n_splits=WF_N_SPLITS)
            if fold_idx >= len(splits):
                # Bu ticker'da yeterli split yok — tamamını train'e ekle
                train_X_parts.append(tX)
                train_y_parts.append(ty)
                continue

            train_idx, test_idx = splits[fold_idx]
            train_X_parts.append(tX.iloc[train_idx])
            train_y_parts.append(ty.iloc[train_idx])
            test_X_parts.append(tX.iloc[test_idx])
            test_y_parts.append(ty.iloc[test_idx])

        if not test_X_parts:
            continue

        X_train = pd.concat(train_X_parts)
        y_train = pd.concat(train_y_parts)
        X_test = pd.concat(test_X_parts)
        y_test = pd.concat(test_y_parts)

        # Sınıf dengesizliği: scale_pos_weight
        neg_count = (y_train == 0).sum()
        pos_count = (y_train == 1).sum()
        spw = neg_count / pos_count if pos_count > 0 else 1.0

        model = XGBClassifier(
            n_estimators=300,
            max_depth=4,
            learning_rate=0.03,
            subsample=0.8,
            colsample_bytree=0.7,
            scale_pos_weight=spw,
            eval_metric="logloss",
            random_state=42,
            reg_alpha=0.1,
            reg_lambda=1.0,
        )
        model.fit(X_train, y_train, verbose=False)

        pred = model.predict(X_test)
        acc = accuracy_score(y_test, pred)
        prec = precision_score(y_test, pred, zero_division=0)
        fold_scores.append(acc)
        fold_precisions.append(prec)
        print(f"  Fold {fold_idx+1}: Acc={acc*100:.1f}% | Precision(buy)={prec*100:.1f}%")

    avg_acc = np.mean(fold_scores) * 100 if fold_scores else 0
    avg_prec = np.mean(fold_precisions) * 100 if fold_precisions else 0
    print(f"\n📈 CV Sonuç: Acc=%{avg_acc:.1f} (±{np.std(fold_scores)*100:.1f}) | Precision=%{avg_prec:.1f}")

    # ── 3. FINAL MODEL ──
    neg_count = (y_full == 0).sum()
    pos_count = (y_full == 1).sum()
    spw = neg_count / pos_count if pos_count > 0 else 1.0

    final_model = XGBClassifier(
        n_estimators=300,
        max_depth=4,
        learning_rate=0.03,
        subsample=0.8,
        colsample_bytree=0.7,
        scale_pos_weight=spw,
        eval_metric="logloss",
        random_state=42,
        reg_alpha=0.1,
        reg_lambda=1.0,
    )
    final_model.fit(X_full, y_full, verbose=False)
    joblib.dump(final_model, MODEL_PATH)
    print(f"\n✅ Model kaydedildi: {MODEL_PATH}")

    # Feature importance
    imp = pd.Series(final_model.feature_importances_, index=X_full.columns)
    imp = imp[~imp.index.str.startswith("ticker_h")]  # hash feature'ları hariç
    imp = imp.sort_values(ascending=False)
    print("\n🏆 Önemli Features (ticker hash hariç):")
    for feat, val in imp.head(10).items():
        print(f"  {feat}: {val:.3f}")

    meta = {
        "version": "2.0",
        "train_date": pd.Timestamp.now().strftime("%Y-%m-%d %H:%M"),
        "samples": len(X_full),
        "tickers": len(used_tickers),
        "ticker_list": used_tickers,
        "accuracy_cv": round(avg_acc, 1),
        "precision_cv": round(avg_prec, 1),
        "buy_ratio": round(buy_ratio * 100, 1),
        "features": list(X_full.columns),
        "label_method": "adaptive_atr",
        "label_horizon": LABEL_HORIZON,
        "cv_method": "ticker_aware_walk_forward",
        "n_splits": WF_N_SPLITS,
        "ticker_hash_buckets": TICKER_HASH_BUCKETS,
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    return {"status": "success", "accuracy": avg_acc, "precision": avg_prec}


def _predict_row(model, features: pd.DataFrame, ticker: str | None = None) -> dict:
    meta = _load_model_meta()
    row = features.iloc[[-1]].copy()
    row = _add_ticker_features(row, ticker)
    row = _align_to_training_columns(row, meta.get("features"))

    prob = model.predict_proba(row)[0]
    buy_prob = float(prob[1])

    if buy_prob >= 0.70:
        ml_signal = "strong_buy"
    elif buy_prob >= 0.55:
        ml_signal = "buy"
    elif buy_prob <= 0.30:
        ml_signal = "strong_sell"
    elif buy_prob <= 0.45:
        ml_signal = "sell"
    else:
        ml_signal = "neutral"

    return {
        "ml_signal": ml_signal,
        "ml_probability": round(buy_prob, 3),
        "ml_confidence": round(abs(buy_prob - 0.5) * 200, 1),
    }


def predict_signal(ticker: str, period: str = "5y") -> dict:
    """Eğitilmiş modelle tahmin."""
    if not os.path.exists(MODEL_PATH):
        return {"ml_signal": "no_model", "ml_probability": 0.5, "ml_confidence": 0}

    model = joblib.load(MODEL_PATH)

    df = fetch_data(ticker, period)
    if df.empty:
        return {"ml_signal": "no_data", "ml_probability": 0.5, "ml_confidence": 0}

    df = compute_indicators(df)
    features = prepare_features(df)

    if features.empty:
        return {"ml_signal": "no_features", "ml_probability": 0.5, "ml_confidence": 0}

    return _predict_row(model, features, ticker=ticker)


def predict_from_df(df: pd.DataFrame, ticker: str | None = None) -> dict:
    """Hazır DataFrame ile tahmin."""
    if not os.path.exists(MODEL_PATH):
        return {"ml_signal": "no_model", "ml_probability": 0.5, "ml_confidence": 0}

    model = joblib.load(MODEL_PATH)
    features = prepare_features(df)

    if features.empty:
        return {"ml_signal": "no_features", "ml_probability": 0.5, "ml_confidence": 0}

    return _predict_row(model, features, ticker=ticker)


if __name__ == "__main__":
    from batch import get_watchlist_from_db
    tickers = get_watchlist_from_db()
    if not tickers:
        print("Watchlist boş! borsa.db'ye hisse ekle.")
    else:
        result = train_model(tickers, period="5y")
        if result["status"] == "success":
            print(f"\n🎯 Test tahminleri:")
            for t in tickers[:5]:
                pred = predict_signal(t)
                print(f"  {t}: {pred['ml_signal']} (prob={pred['ml_probability']:.2f})")