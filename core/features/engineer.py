"""
Lean Feature Engineer — ~24 carefully chosen, non-redundant features.

Replaces the legacy 300+ feature engineer which caused 1:3.5 feature/sample
overfitting. These features are chosen to cover the five economic dimensions
of a candle (trend, momentum, volatility, microstructure, regime) without
redundancy.

NO LOOKAHEAD: every feature is computed on bar t using info available at or
before close of bar t. The downstream walk-forward will use these features
to predict bar t+1.

NO pandas-ta or `ta` dependency — pure numpy/pandas. Works on Python 3.11+.
"""
from __future__ import annotations

import logging
from typing import Optional

import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)


FEATURE_NAMES: list[str] = [
    # Trend (4)
    "ema_50_dist", "ema_200_dist", "adx_14", "donchian_pos_20",
    # Momentum (3)
    "rsi_14", "macd_hist", "roc_10",
    # Volatility (3)
    "atr_pct_14", "bb_width_20", "realized_vol_20",
    # Microstructure (3)
    "volume_roc_5", "volume_zscore_20", "range_pct",
    # Multi-timeframe proxies (3)
    "trend_4h_sign", "rsi_smoothed_4", "above_ema_200",
    # Regime (3)
    "vol_regime", "trend_regime", "session",
    # Time (2)
    "hour_of_day", "day_of_week",
    # Returns (3)
    "return_1", "return_5", "return_lag_1",
]


# ---------- helpers (pure-numpy / pandas, no pandas-ta) ----------

def _ema(s: pd.Series, span: int) -> pd.Series:
    return s.ewm(span=span, adjust=False).mean()


def _rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def _macd_hist(close: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.Series:
    macd = _ema(close, fast) - _ema(close, slow)
    sig = _ema(macd, signal)
    return macd - sig


def _atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    prev_close = close.shift(1)
    tr = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / period, adjust=False).mean()


def _adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    up_move = high.diff()
    down_move = -low.diff()
    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)

    atr = _atr(high, low, close, period)
    plus_di = 100 * pd.Series(plus_dm, index=high.index).ewm(alpha=1 / period, adjust=False).mean() / atr
    minus_di = 100 * pd.Series(minus_dm, index=high.index).ewm(alpha=1 / period, adjust=False).mean() / atr
    dx = (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan) * 100
    return dx.ewm(alpha=1 / period, adjust=False).mean()


def _bb_width(close: pd.Series, period: int = 20, n_std: float = 2.0) -> pd.Series:
    ma = close.rolling(period).mean()
    sd = close.rolling(period).std()
    return (2 * n_std * sd) / ma  # width as fraction of MA


def _session_from_hour(hour: pd.Series) -> pd.Series:
    """
    UTC hour → trading session bucket.
    0=Asia (22-06), 1=London (07-12), 2=NY (13-16), 3=London+NY overlap (12-15 already counted)
    Simplified to 4 buckets: 0=Asia, 1=London-only, 2=NY-only, 3=Overlap.
    """
    s = pd.Series(0, index=hour.index, dtype=int)
    s[hour.between(7, 11)] = 1
    s[hour.between(13, 16)] = 2
    s[hour == 12] = 3
    return s


class LeanFeatureEngineer:
    """
    Build ~24 features per bar. Returns the feature DataFrame (no OHLCV columns).
    """

    def __init__(self, vol_regime_quantiles=(0.33, 0.67), trend_regime_thresholds=(20.0, 40.0)):
        self.vol_q = vol_regime_quantiles
        self.trend_thr = trend_regime_thresholds

    def create_features(self, df: pd.DataFrame, symbol: Optional[str] = None) -> pd.DataFrame:
        """
        df: OHLCV DataFrame with DatetimeIndex and columns: open, high, low, close, volume.
        Returns: DataFrame with FEATURE_NAMES columns (same index as df), warmup rows dropped.
        """
        required = {"open", "high", "low", "close", "volume"}
        missing = required - set(df.columns)
        if missing:
            raise ValueError(f"Input df missing required OHLCV columns: {missing}")
        if not isinstance(df.index, pd.DatetimeIndex):
            raise TypeError("Input df must have a DatetimeIndex")

        close, high, low, volume = df["close"], df["high"], df["low"], df["volume"]
        out = pd.DataFrame(index=df.index)

        # --- Trend ---
        ema_50 = _ema(close, 50)
        ema_200 = _ema(close, 200)
        out["ema_50_dist"] = (close - ema_50) / close
        out["ema_200_dist"] = (close - ema_200) / close
        out["adx_14"] = _adx(high, low, close, 14)
        donchian_high = high.rolling(20).max()
        donchian_low = low.rolling(20).min()
        out["donchian_pos_20"] = (close - donchian_low) / (donchian_high - donchian_low).replace(0, np.nan)

        # --- Momentum ---
        out["rsi_14"] = _rsi(close, 14)
        out["macd_hist"] = _macd_hist(close)
        out["roc_10"] = close.pct_change(10) * 100

        # --- Volatility ---
        atr = _atr(high, low, close, 14)
        out["atr_pct_14"] = atr / close
        out["bb_width_20"] = _bb_width(close, 20)
        returns_1 = close.pct_change()
        out["realized_vol_20"] = returns_1.rolling(20).std() * np.sqrt(252 * 24)

        # --- Microstructure ---
        out["volume_roc_5"] = volume.pct_change(5)
        vol_mean = volume.rolling(20).mean()
        vol_std = volume.rolling(20).std().replace(0, np.nan)
        out["volume_zscore_20"] = (volume - vol_mean) / vol_std
        out["range_pct"] = (high - low) / close

        # --- Multi-timeframe proxies (on 1h data: 4h ≈ 4-bar, 1d ≈ 24-bar) ---
        out["trend_4h_sign"] = np.sign(close - close.rolling(4).mean())
        out["rsi_smoothed_4"] = out["rsi_14"].rolling(4).mean()
        out["above_ema_200"] = (close > ema_200).astype(int)

        # --- Regime ---
        out["vol_regime"] = self._bucket_quantile(out["realized_vol_20"], self.vol_q)
        out["trend_regime"] = self._bucket_threshold(out["adx_14"], self.trend_thr)
        out["session"] = _session_from_hour(df.index.hour.to_series(index=df.index))

        # --- Time ---
        out["hour_of_day"] = df.index.hour
        out["day_of_week"] = df.index.dayofweek

        # --- Returns ---
        out["return_1"] = returns_1
        out["return_5"] = close.pct_change(5)
        out["return_lag_1"] = returns_1.shift(1)

        # Clean inf/nan — drop warmup rows where any required indicator is still NaN
        out = out.replace([np.inf, -np.inf], np.nan)
        initial = len(out)
        out = out.dropna()
        dropped = initial - len(out)
        if dropped > 0:
            logger.info(f"[{symbol or 'feat'}] Dropped {dropped} warmup rows (need ~200 for EMA200)")

        # Sanity check we built every advertised feature
        assert list(out.columns) == FEATURE_NAMES, (
            f"Feature mismatch.\nExpected: {FEATURE_NAMES}\nGot:      {list(out.columns)}"
        )
        return out

    @staticmethod
    def _bucket_quantile(series: pd.Series, quantiles=(0.33, 0.67)) -> pd.Series:
        """Bucket a continuous series into 0/1/2 based on rolling quantiles."""
        # Use expanding quantile to avoid lookahead bias
        q1 = series.expanding(min_periods=100).quantile(quantiles[0])
        q2 = series.expanding(min_periods=100).quantile(quantiles[1])
        out = pd.Series(1, index=series.index, dtype=float)  # default = mid
        out[series <= q1] = 0
        out[series >= q2] = 2
        return out

    @staticmethod
    def _bucket_threshold(series: pd.Series, thresholds=(20.0, 40.0)) -> pd.Series:
        """Bucket ADX-like series into 0/1/2 (range / weak trend / strong trend)."""
        out = pd.Series(1, index=series.index, dtype=float)  # default = weak
        out[series < thresholds[0]] = 0
        out[series >= thresholds[1]] = 2
        return out
