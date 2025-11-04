"""
ADAPTIVE V3 TRAINING - Symbol-specific thresholds
- Uses SMALLER thresholds for quiet pairs (EURUSD, GBPUSD)
- Uses LARGER thresholds for volatile pairs (XAUUSD)
- Fast training (same speed as train_v3_fast.py)
"""

import sys
import os

script_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(script_dir, 'src')
sys.path.insert(0, src_dir)

import pandas as pd
import numpy as np
import yaml
from datetime import datetime, timedelta
import MetaTrader5 as mt5

from ultimate_features_v3 import UltimateFeatureEngineerV3
from utils import TradingLogger
import joblib
from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, classification_report


# ADAPTIVE THRESHOLDS based on symbol volatility
SYMBOL_THRESHOLDS = {
    # Major Forex (low volatility) = 2 pips
    'EURUSD': 0.0002,  # 0.02% = 2 pips
    'GBPUSD': 0.0002,  # 0.02% = 2 pips
    'USDJPY': 0.0002,  # 0.02% = 2 pips (but in JPY: ~3 pips)
    'AUDUSD': 0.0003,  # 0.03% = 3 pips (slightly more volatile)
    'NZDUSD': 0.0003,  # 0.03% = 3 pips
    'USDCAD': 0.0003,  # 0.03% = 3 pips
    
    # Gold (high volatility) = 0.5%
    'XAUUSD': 0.005,   # 0.5% = ~$12 (Gold moves more)
}


def load_data(symbol: str, months: int = 3) -> pd.DataFrame:
    """Load existing CSV data"""
    logger = TradingLogger("data_loader").get_logger()
    
    data_dir = os.path.join(script_dir, 'data')
    data_files = [f for f in os.listdir(data_dir) 
                 if f.startswith(symbol) and '5m' in f.lower() and f.endswith('.csv')]
    
    if data_files:
        data_files.sort(key=lambda x: os.path.getsize(os.path.join(data_dir, x)), reverse=True)
        best_file = data_files[0]
        
        logger.info(f"📂 Loading: {best_file}")
        
        df = pd.read_csv(os.path.join(data_dir, best_file))
        
        if 'time' in df.columns:
            df['time'] = pd.to_datetime(df['time'])
            df.set_index('time', inplace=True)
        elif 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df.rename(columns={'timestamp': 'time'}, inplace=True)
            df.set_index('time', inplace=True)
        
        cutoff_date = datetime.now() - timedelta(days=months * 30)
        df = df[df.index >= cutoff_date]
        
        logger.info(f"  ✅ {len(df)} bars")
        return df
    
    # Fallback: collect from MT5
    logger.info(f"📊 Collecting from MT5...")
    
    if not mt5.initialize():
        logger.error("MT5 init failed")
        return pd.DataFrame()
    
    to_date = datetime.now()
    from_date = to_date - timedelta(days=months * 30)
    
    rates = mt5.copy_rates_range(symbol, mt5.TIMEFRAME_M5, from_date, to_date)
    mt5.shutdown()
    
    if rates is None or len(rates) == 0:
        return pd.DataFrame()
    
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.set_index('time', inplace=True)
    
    return df


def train_adaptive(symbol: str, config: dict):
    """Fast training with ADAPTIVE threshold"""
    logger = TradingLogger(f"train_{symbol}").get_logger()
    
    # Get symbol-specific threshold
    threshold = SYMBOL_THRESHOLDS.get(symbol, 0.0003)
    
    print(f"\n{'='*80}")
    print(f"🚀 TRAINING {symbol}")
    print(f"   Threshold: {threshold} ({threshold*100:.3f}%)")
    print(f"{'='*80}")
    
    # Load data
    logger.info("[1/5] Loading data...")
    df = load_data(symbol, months=3)
    
    if df.empty or len(df) < 1000:
        logger.error(f"Insufficient data")
        return None
    
    # Feature engineering
    logger.info("\n[2/5] Engineering features...")
    fe = UltimateFeatureEngineerV3(config)
    df_features = fe.add_all_features(df, symbol)
    
    if df_features is None or df_features.empty:
        return None
    
    df_features = df_features.dropna()
    logger.info(f"  ✅ {len(df_features)} rows")
    
    # Create target with ADAPTIVE threshold
    logger.info("\n[3/5] Creating target...")
    
    future_returns = df_features['close'].shift(-5) / df_features['close'] - 1
    
    df_features['target'] = 0  # HOLD
    df_features.loc[future_returns > threshold, 'target'] = 1   # BUY
    df_features.loc[future_returns < -threshold, 'target'] = -1  # SELL
    
    df_features = df_features.dropna(subset=['target'])
    
    # Check distribution
    target_dist = df_features['target'].value_counts()
    buy_count = target_dist.get(1, 0)
    sell_count = target_dist.get(-1, 0)
    hold_count = target_dist.get(0, 0)
    total = len(df_features)
    
    buy_pct = buy_count / total * 100
    sell_pct = sell_count / total * 100
    hold_pct = hold_count / total * 100
    
    print(f"   📊 Distribution:")
    print(f"      BUY:  {buy_count:5d} ({buy_pct:5.1f}%)")
    print(f"      SELL: {sell_count:5d} ({sell_pct:5.1f}%)")
    print(f"      HOLD: {hold_count:5d} ({hold_pct:5.1f}%)")
    
    # Warn if distribution is bad
    if hold_pct > 70:
        print(f"   ⚠️  WARNING: {hold_pct:.1f}% HOLD - still high!")
    elif buy_pct < 15 or sell_pct < 15:
        print(f"   ⚠️  WARNING: Low BUY/SELL signals!")
    else:
        print(f"   ✅ Distribution looks good!")
    
    # Train/Test split
    logger.info("\n[4/5] Preparing data...")
    
    split_idx = int(len(df_features) * 0.8)
    train_df = df_features.iloc[:split_idx]
    test_df = df_features.iloc[split_idx:]
    
    feature_cols = [col for col in df_features.columns 
                    if col not in ['target', 'open', 'high', 'low', 'close', 'volume', 'spread', 'tick_volume', 'real_volume']]
    
    X_train = train_df[feature_cols]
    y_train = train_df['target']
    X_test = test_df[feature_cols]
    y_test = test_df['target']
    
    # Remap labels
    label_mapping = {-1: 0, 0: 1, 1: 2}
    reverse_mapping = {0: -1, 1: 0, 2: 1}
    
    y_train_mapped = y_train.map(label_mapping)
    y_test_mapped = y_test.map(label_mapping)
    
    # Scale
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train XGBoost
    logger.info("\n[5/5] Training XGBoost...")
    
    param_dist = {
        'n_estimators': [200, 300],
        'max_depth': [5, 7, 10],
        'learning_rate': [0.05, 0.1],
        'subsample': [0.8, 1.0],
        'colsample_bytree': [0.8, 1.0],
        'min_child_weight': [1, 3],
        'gamma': [0, 0.1],
    }
    
    base_model = XGBClassifier(
        random_state=42,
        eval_metric='mlogloss',
        tree_method='hist',
        n_jobs=4
    )
    
    tscv = TimeSeriesSplit(n_splits=3)
    
    search = RandomizedSearchCV(
        base_model,
        param_distributions=param_dist,
        n_iter=10,
        cv=tscv,
        scoring='accuracy',
        n_jobs=2,
        random_state=42,
        verbose=1
    )
    
    search.fit(X_train_scaled, y_train_mapped)
    
    best_model = search.best_estimator_
    
    # Evaluate
    logger.info("\n[6/6] Evaluating...")
    
    y_pred_mapped = best_model.predict(X_test_scaled)
    y_pred = pd.Series(y_pred_mapped).map(reverse_mapping).values
    
    accuracy = accuracy_score(y_test, y_pred)
    
    print("\n" + classification_report(y_test, y_pred, target_names=['SELL', 'HOLD', 'BUY']))
    
    # Check if model is broken
    unique_predictions = np.unique(y_pred)
    if len(unique_predictions) == 1:
        print(f"\n❌ MODEL BROKEN! Only predicting: {unique_predictions[0]}")
        return None
    
    # Save model
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    model_filename = f'{symbol}_v3_adaptive_{timestamp}.pkl'
    models_dir = os.path.join(script_dir, 'models')
    os.makedirs(models_dir, exist_ok=True)
    model_path = os.path.join(models_dir, model_filename)
    
    model_dict = {
        'model': best_model,
        'models': [best_model],
        'feature_columns': feature_cols,
        'feature_names': feature_cols,
        'scaler': scaler,
        'training_date': datetime.now().isoformat(),
        'threshold': threshold,
        'accuracies': {'xgboost': accuracy * 100},
        'best_params': search.best_params_,
        'symbol': symbol,
        'distribution': {
            'buy': buy_pct,
            'sell': sell_pct,
            'hold': hold_pct
        }
    }
    
    joblib.dump(model_dict, model_path)
    
    print(f"\n✅ {symbol} DONE! Accuracy: {accuracy*100:.2f}%")
    print(f"   💾 Saved: {model_filename}\n")
    
    return accuracy


def main():
    """Main training loop"""
    
    config_path = os.path.join(script_dir, 'config', 'config.yaml')
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Only retrain broken models (skip XAUUSD/NZDUSD which are good)
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD']
    
    print("\n" + "="*80)
    print("🚀 ADAPTIVE V3 TRAINING - Symbol-Specific Thresholds")
    print("="*80)
    print(f"📊 Retraining: {', '.join(symbols)}")
    print(f"⏱️  Estimated Time: ~25-35 minutes")
    print(f"💡 Using adaptive thresholds (2-3 pips for Forex)")
    print("="*80)
    print("\nThresholds:")
    for symbol in symbols:
        threshold = SYMBOL_THRESHOLDS.get(symbol, 0.0003)
        print(f"  {symbol}: {threshold} ({threshold*100:.3f}%)")
    print("="*80 + "\n")
    
    input("Press ENTER to start...")
    
    results = {}
    
    for symbol in symbols:
        try:
            acc = train_adaptive(symbol, config)
            results[symbol] = acc
        except Exception as e:
            print(f"\n❌ ERROR training {symbol}: {str(e)}\n")
            import traceback
            traceback.print_exc()
            results[symbol] = None
    
    # Summary
    print("\n" + "="*80)
    print("📊 TRAINING SUMMARY")
    print("="*80 + "\n")
    
    for symbol, acc in results.items():
        if acc:
            status = "✅" if 0.4 <= acc <= 0.9 else "⚠️"
            print(f"{status} {symbol}: {acc*100:.2f}%")
        else:
            print(f"❌ {symbol}: FAILED")
    
    print("\n" + "="*80)
    print("✅ ADAPTIVE TRAINING COMPLETE!")
    print("="*80)
    print("\n💡 XAUUSD & NZDUSD models from previous training are already good!")
    print("   Use the *_v3_fast_* models for those symbols.\n")


if __name__ == '__main__':
    main()

