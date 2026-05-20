"""
WALK-FORWARD EVALUATION
=======================
Echtes rolling-window Walk-Forward für ehrliche Out-of-Sample Validierung.

Replaces the fake "walk_forward" in TRAIN_PRODUCTION_MODELS.py which was
just a single 80/20 split.

Default: 60 days train / 20 days test / step 7 days → ~12+ folds per year.
Logs Sharpe, Win-Rate, Profit-Factor, Max-Drawdown per fold.

Usage:
    python scripts/walkforward_eval.py --pair EURUSD --from 2024-01-01 --to 2025-01-01
    python scripts/walkforward_eval.py --pairs EURUSD,GBPUSD --train-days 60 --test-days 20 --step-days 7
"""

import argparse
import json
import logging
import os
import sys
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Optional

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from xgboost import XGBClassifier
from sklearn.preprocessing import StandardScaler


def _build_features(df: pd.DataFrame, symbol: str, mode: str) -> pd.DataFrame:
    """Choose between the legacy 300+ feature engineer and the lean ~24 one."""
    if mode == "lean":
        from core.features import LeanFeatureEngineer
        engineer = LeanFeatureEngineer()
        feats = engineer.create_features(df, symbol=symbol)
        # Lean engineer returns features only — attach close so target/return logic works
        feats["close"] = df["close"].reindex(feats.index)
        feats["high"] = df["high"].reindex(feats.index)
        feats["low"] = df["low"].reindex(feats.index)
        feats["open"] = df["open"].reindex(feats.index)
        feats["volume"] = df["volume"].reindex(feats.index)
        return feats
    if mode == "legacy":
        from production_feature_engineer import ProductionFeatureEngineer
        return ProductionFeatureEngineer().create_all_features(df.copy(), symbol=symbol)
    raise ValueError(f"Unknown features mode: {mode!r} (expected 'lean' or 'legacy')")


logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)


@dataclass
class FoldResult:
    fold: int
    train_start: str
    train_end: str
    test_start: str
    test_end: str
    n_train: int
    n_test: int
    n_trades: int
    win_rate: float
    sharpe: float
    profit_factor: float
    max_drawdown: float
    total_return: float


TIMEFRAME_BARS_PER_YEAR = {
    "5m":  252 * 24 * 12,
    "15m": 252 * 24 * 4,
    "1h":  252 * 24,
    "4h":  252 * 6,
    "1d":  252,
}


def load_ohlcv(pair: str, data_dir: Path, timeframe: str = "1h") -> pd.DataFrame:
    """Load OHLCV CSV for a pair, preferring the requested timeframe."""
    candidates = [
        data_dir / "production" / pair / f"{pair}_{timeframe}_market.csv",
        data_dir / "production" / pair / f"{timeframe}" / "market_data.csv",
        data_dir / pair / f"{pair}_{timeframe}.csv",
        # Fallback: any timeframe we can find
        data_dir / "production" / pair / f"{pair}_1h_market.csv",
        data_dir / "production" / pair / f"{pair}_4h_market.csv",
        data_dir / "production" / pair / f"{pair}_1d_market.csv",
    ]
    for path in candidates:
        if path.exists():
            logger.info(f"Loading {timeframe} data from {path}")
            df = pd.read_csv(path)
            time_col = next((c for c in ('time', 'timestamp', 'date') if c in df.columns), None)
            if time_col:
                df[time_col] = pd.to_datetime(df[time_col])
                df.set_index(time_col, inplace=True)
            return df.sort_index()
    raise FileNotFoundError(f"No OHLCV CSV found for {pair} (timeframe={timeframe}). "
                            f"Looked in: {[str(c) for c in candidates]}")


def build_target(df: pd.DataFrame, horizon: int = 1, pip_threshold: float = 0.0) -> pd.Series:
    """
    3-class target: 0=HOLD, 1=BUY, 2=SELL.
    Only label BUY/SELL when |move| > pip_threshold (as fraction of price).
    For EUR/USD: 0.0010 = 10 pips. For BTC/USDT: 0.005 = 50 bps.
    Setting pip_threshold > 0 fixes target class imbalance: tiny noise moves
    get labeled HOLD instead of BUY/SELL, which dominates the target with noise.
    """
    forward_return = df['close'].shift(-horizon) / df['close'] - 1.0
    target = pd.Series(0, index=df.index, name='target')
    target[forward_return > pip_threshold] = 1
    target[forward_return < -pip_threshold] = 2
    return target


def compute_metrics(returns: pd.Series, bars_per_year: int = TIMEFRAME_BARS_PER_YEAR["1h"]) -> dict:
    """Sharpe, win-rate, profit-factor, max-drawdown on a returns series.

    `returns` must include ALL bars (HOLD bars = 0.0). Sharpe is annualized
    over the full bar period, not only the trade periods — the previous
    'only-trades' version exploded Sharpe to >20 because it ignored the
    fact that the strategy is flat most of the time.
    """
    trades = returns[returns != 0.0]
    n_trades = int(len(trades))

    if n_trades == 0:
        return dict(n_trades=0, win_rate=0.0, sharpe=0.0,
                    profit_factor=0.0, max_drawdown=0.0, total_return=0.0)

    wins = trades[trades > 0]
    losses = trades[trades < 0]
    win_rate = float(len(wins) / n_trades * 100)

    # Standard Sharpe: per-bar mean/std of FULL returns series, annualized
    std_all = returns.std()
    sharpe = float(returns.mean() / std_all * np.sqrt(bars_per_year)) if std_all > 0 else 0.0

    gross_profit = float(wins.sum())
    gross_loss = float(abs(losses.sum()))
    profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')

    cum = (1 + returns).cumprod()
    running_max = cum.expanding().max()
    drawdown = (cum - running_max) / running_max
    max_dd = float(drawdown.min() * 100)
    total_return = float((cum.iloc[-1] - 1) * 100)

    return dict(n_trades=n_trades, win_rate=win_rate, sharpe=sharpe,
                profit_factor=profit_factor, max_drawdown=max_dd,
                total_return=total_return)


def run_fold(
    df_features: pd.DataFrame,
    target: pd.Series,
    train_start: pd.Timestamp,
    train_end: pd.Timestamp,
    test_start: pd.Timestamp,
    test_end: pd.Timestamp,
    min_confidence: float,
    fold_idx: int,
    transaction_cost: float = 0.0003,
    event_mask: Optional[pd.Series] = None,
    bars_per_year: int = TIMEFRAME_BARS_PER_YEAR["1h"],
) -> Optional[FoldResult]:
    feature_cols = [c for c in df_features.columns
                    if c not in ('open', 'high', 'low', 'close', 'volume', 'target')]

    train_mask = (df_features.index >= train_start) & (df_features.index < train_end)
    test_mask = (df_features.index >= test_start) & (df_features.index < test_end)

    X_train = df_features.loc[train_mask, feature_cols].values
    y_train = target.loc[train_mask].values
    X_test = df_features.loc[test_mask, feature_cols].values
    y_test = target.loc[test_mask].values
    close_test = df_features.loc[test_mask, 'close']

    if len(X_train) < 100 or len(X_test) < 20:
        logger.warning(f"  Fold {fold_idx}: too few samples (train={len(X_train)}, test={len(X_test)}), skipping")
        return None

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    model = XGBClassifier(
        objective='multi:softprob', num_class=3,
        max_depth=4, n_estimators=300, learning_rate=0.05,
        subsample=0.7, colsample_bytree=0.7, reg_lambda=2.0,
        random_state=42, n_jobs=-1, verbosity=0,
    )
    model.fit(X_train_s, y_train)

    proba = model.predict_proba(X_test_s)
    pred = proba.argmax(axis=1)
    confidence = proba.max(axis=1)

    # Forward return (no lookahead) — return realized on bar AFTER signal
    forward_returns = close_test.pct_change().shift(-1).fillna(0).values

    strategy_returns = np.zeros(len(pred))
    take = confidence >= min_confidence
    # Block trades during high-impact event windows (NFP/FOMC/CPI/ECB)
    if event_mask is not None:
        event_block = event_mask.reindex(close_test.index).fillna(False).values
        take = take & ~event_block
    buy_mask = (pred == 1) & take
    sell_mask = (pred == 2) & take
    # Subtract transaction_cost per trade (round-trip spread + slippage)
    strategy_returns[buy_mask] = forward_returns[buy_mask] - transaction_cost
    strategy_returns[sell_mask] = -forward_returns[sell_mask] - transaction_cost
    strategy_returns = strategy_returns[:-1]  # drop last (no fwd return)

    metrics = compute_metrics(pd.Series(strategy_returns), bars_per_year=bars_per_year)

    return FoldResult(
        fold=fold_idx,
        train_start=str(train_start.date()),
        train_end=str(train_end.date()),
        test_start=str(test_start.date()),
        test_end=str(test_end.date()),
        n_train=len(X_train),
        n_test=len(X_test),
        **metrics,
    )


def walk_forward(
    pair: str,
    data_dir: Path,
    date_from: Optional[str],
    date_to: Optional[str],
    train_days: int,
    test_days: int,
    step_days: int,
    min_confidence: float,
    horizon: int,
    transaction_cost: float = 0.0003,
    features_mode: str = "legacy",
    pip_threshold: float = 0.0,
    skip_event_hours: float = 0.0,
    timeframe: str = "1h",
) -> List[FoldResult]:
    df = load_ohlcv(pair, data_dir, timeframe=timeframe)
    bars_per_year = TIMEFRAME_BARS_PER_YEAR.get(timeframe, TIMEFRAME_BARS_PER_YEAR["1h"])
    if date_from:
        df = df[df.index >= date_from]
    if date_to:
        df = df[df.index <= date_to]

    if df.empty:
        raise ValueError(f"No bars in date range [{date_from} .. {date_to}] for {pair}")
    if not isinstance(df.index, pd.DatetimeIndex):
        raise TypeError(f"Index for {pair} is {type(df.index).__name__}, expected DatetimeIndex")

    logger.info(f"Building features for {pair} ({features_mode} mode) on {len(df)} bars "
                f"({df.index.min().date()} → {df.index.max().date()})...")
    df_features = _build_features(df, symbol=pair, mode=features_mode)

    target = build_target(df_features, horizon=horizon, pip_threshold=pip_threshold)
    df_features = df_features.loc[target.dropna().index]
    target = target.loc[df_features.index]

    event_mask = None
    if skip_event_hours > 0:
        from core.data import KnownEventsCalendar
        calendar = KnownEventsCalendar()
        event_mask = calendar.imminent_mask(
            df_features.index, symbol=pair,
            hours_before=skip_event_hours, hours_after=skip_event_hours,
        )
        blocked_bars = int(event_mask.sum())
        logger.info(f"Event filter: blocking {blocked_bars} bars "
                    f"(±{skip_event_hours}h around high-impact USD/EUR events)")

    if df_features.empty:
        raise ValueError(
            f"df_features is empty for {pair} after feature engineering + target alignment. "
            f"Likely cause: too many warmup NaN rows. Try a longer date range."
        )

    start = df_features.index.min()
    end = df_features.index.max()
    span_days = (end - start).days
    logger.info(f"Walk-forward range: {start.date()} → {end.date()} ({span_days} days, {len(df_features)} rows)")

    if span_days < train_days + test_days:
        raise ValueError(
            f"Date span ({span_days} days) is shorter than train+test "
            f"({train_days}+{test_days}={train_days+test_days} days). "
            f"Either use a longer date range or smaller --train-days/--test-days."
        )

    results: List[FoldResult] = []
    fold_idx = 0
    train_start = start
    max_folds = 500  # hard cap to prevent runaway loops
    while fold_idx < max_folds:
        train_end = train_start + pd.Timedelta(days=train_days)
        test_start = train_end
        test_end = test_start + pd.Timedelta(days=test_days)
        if test_end > end:
            break

        fold = run_fold(df_features, target,
                        train_start, train_end, test_start, test_end,
                        min_confidence, fold_idx, transaction_cost, event_mask,
                        bars_per_year)
        if fold is not None:
            results.append(fold)
            logger.info(f"  Fold {fold_idx:>2} [{fold.test_start} → {fold.test_end}]: "
                        f"trades={fold.n_trades:>4} WR={fold.win_rate:>5.1f}% "
                        f"Sharpe={fold.sharpe:>5.2f} PF={fold.profit_factor:>5.2f} "
                        f"DD={fold.max_drawdown:>6.2f}%")
        fold_idx += 1
        train_start = train_start + pd.Timedelta(days=step_days)

    if fold_idx >= max_folds:
        logger.warning(f"Hit max_folds cap ({max_folds}). Check --step-days vs date range.")

    return results


def summarize(results: List[FoldResult]) -> dict:
    if not results:
        return {}
    df = pd.DataFrame([asdict(r) for r in results])
    return {
        'n_folds': len(df),
        'avg_trades_per_fold': float(df['n_trades'].mean()),
        'median_win_rate': float(df['win_rate'].median()),
        'median_sharpe': float(df['sharpe'].median()),
        'median_profit_factor': float(df['profit_factor'].replace([np.inf, -np.inf], np.nan).median()),
        'worst_drawdown': float(df['max_drawdown'].min()),
        'pct_folds_profitable': float((df['total_return'] > 0).mean() * 100),
    }


def main():
    parser = argparse.ArgumentParser(description='Walk-forward evaluation')
    parser.add_argument('--pair', help='Single pair to evaluate (e.g. EURUSD)')
    parser.add_argument('--pairs', help='Comma-separated pairs (e.g. EURUSD,GBPUSD)')
    parser.add_argument('--from', dest='date_from', help='Start date YYYY-MM-DD')
    parser.add_argument('--to', dest='date_to', help='End date YYYY-MM-DD')
    parser.add_argument('--train-days', type=int, default=60)
    parser.add_argument('--test-days', type=int, default=20)
    parser.add_argument('--step-days', type=int, default=7)
    parser.add_argument('--min-confidence', type=float,
                        default=float(os.environ.get('STARTRADE_MIN_CONFIDENCE', '0.90')),
                        help='Probability threshold (0-1). Default 0.90 = very selective.')
    parser.add_argument('--horizon', type=int, default=1, help='Forward bars for target')
    parser.add_argument('--transaction-cost', type=float, default=0.0003,
                        help='Round-trip cost as fraction of price (default 0.0003 = 3bps ≈ '
                             '2 pips spread + 1 pip slippage for EUR/USD)')
    parser.add_argument('--features', choices=['legacy', 'lean'], default='legacy',
                        help='legacy = old 300+ feature engineer; '
                             'lean = new ~24-feature engineer (Phase 3)')
    parser.add_argument('--pip-threshold', type=float, default=0.0,
                        help='Minimum |move| as fraction of price to label as BUY/SELL. '
                             '0.0010 = 10 pips for EUR/USD. Reduces target noise.')
    parser.add_argument('--skip-event-hours', type=float, default=0.0,
                        help='Skip trades within +/- N hours of high-impact macro events '
                             '(NFP/FOMC/CPI/ECB). 2.0 is a sensible default for Forex.')
    parser.add_argument('--timeframe', choices=list(TIMEFRAME_BARS_PER_YEAR.keys()), default='1h',
                        help='OHLCV timeframe to use. 4h has stronger trends than 1h for Forex.')
    parser.add_argument('--data-dir', default='data')
    parser.add_argument('--out', default='walkforward_results.json')
    args = parser.parse_args()

    pairs = []
    if args.pair:
        pairs.append(args.pair)
    if args.pairs:
        pairs.extend(p.strip() for p in args.pairs.split(',') if p.strip())
    if not pairs:
        parser.error('Provide --pair or --pairs')

    data_dir = Path(args.data_dir)
    all_results = {}
    for pair in pairs:
        logger.info(f"\n{'='*70}\n{pair}\n{'='*70}")
        try:
            results = walk_forward(
                pair, data_dir, args.date_from, args.date_to,
                args.train_days, args.test_days, args.step_days,
                args.min_confidence, args.horizon, args.transaction_cost,
                args.features, args.pip_threshold, args.skip_event_hours,
                args.timeframe,
            )
            summary = summarize(results)
            all_results[pair] = {
                'summary': summary,
                'folds': [asdict(r) for r in results],
            }
            logger.info(f"\nSummary {pair}: {json.dumps(summary, indent=2)}")
        except Exception as exc:
            logger.exception(f"Failed for {pair}: {exc}")
            all_results[pair] = {'error': str(exc)}

    Path(args.out).write_text(json.dumps(all_results, indent=2))
    logger.info(f"\nResults written to {args.out}")


if __name__ == '__main__':
    main()
