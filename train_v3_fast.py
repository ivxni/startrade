"""
FAST V3 TRAINING - Optimized for Speed + Quality
- Uses 3 months data (not 6) = faster feature engineering
- Single best model (XGBoost only) = no unnecessary training
- Light hyperparameter tuning = 10 iterations instead of 30
- CPU limit (50%) = PC doesn't freeze
- Better threshold (0.0005) = balanced predictions
"""

import sys
import os

# Add src/ to Python path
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


def load_data(symbol: str, months: int = 3) -> pd.DataFrame:
    """
    Load existing CSV data (prefer existing to save time)
    
    Args:
        symbol: Trading symbol
        months: Target months of data
        
    Returns:
        DataFrame with historical data
    """
    logger = TradingLogger("data_loader").get_logger()
    
    # Try loading existing data first
    data_dir = os.path.join(script_dir, 'data')
    data_files = [f for f in os.listdir(data_dir) 
                 if f.startswith(symbol) and '5m' in f.lower() and f.endswith('.csv')]
    
    if data_files:
        # Load the LONGEST file
        data_files.sort(key=lambda x: os.path.getsize(os.path.join(data_dir, x)), reverse=True)
        best_file = data_files[0]
        
        logger.info(f"📂 Loading: {best_file}")
        
        df = pd.read_csv(os.path.join(data_dir, best_file))
        
        # Parse time column
        if 'time' in df.columns:
            df['time'] = pd.to_datetime(df['time'])
            df.set_index('time', inplace=True)
        elif 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df.rename(columns={'timestamp': 'time'}, inplace=True)
            df.set_index('time', inplace=True)
        
        # Keep only last N months
        cutoff_date = datetime.now() - timedelta(days=months * 30)
        df = df[df.index >= cutoff_date]
        
        logger.info(f"  ✅ {len(df)} bars ({(df.index.max() - df.index.min()).days} days)")
        
        return df
    
    # If no existing data, collect from MT5
    logger.info(f"📊 Collecting {months} months from MT5...")
    
    if not mt5.initialize():
        logger.error("MT5 init failed")
        return pd.DataFrame()
    
    to_date = datetime.now()
    from_date = to_date - timedelta(days=months * 30)
    
    rates = mt5.copy_rates_range(symbol, mt5.TIMEFRAME_M5, from_date, to_date)
    mt5.shutdown()
    
    if rates is None or len(rates) == 0:
        logger.error(f"Failed to get data for {symbol}")
        return pd.DataFrame()
    
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.set_index('time', inplace=True)
    
    logger.info(f"  ✅ {len(df)} bars")
    
    return df


def train_fast(symbol: str, config: dict):
    """
    Fast training with optimized settings
    """
    logger = TradingLogger(f"train_{symbol}").get_logger()
    
    print(f"\n{'='*80}")
    print(f"🚀 TRAINING {symbol}")
    print(f"{'='*80}")
    
    # STEP 1: Load data (3 months)
    logger.info("[1/5] Loading data...")
    df = load_data(symbol, months=3)
    
    if df.empty or len(df) < 1000:
        logger.error(f"Insufficient data for {symbol}")
        return None
    
    logger.info(f"  ✅ {len(df)} bars")
    
    # STEP 2: Feature engineering
    logger.info("\n[2/5] Engineering features...")
    
    fe = UltimateFeatureEngineerV3(config)
    df_features = fe.add_all_features(df, symbol)
    
    if df_features is None or df_features.empty:
        logger.error("Feature engineering failed")
        return None
    
    df_features = df_features.dropna()
    logger.info(f"  ✅ {len(df_features)} rows, {len(df_features.columns)} features")
    
    # STEP 3: Create target with CORRECT threshold
    logger.info("\n[3/5] Creating target...")
    
    # CRITICAL: 0.05% = 5 pips for M5 scalping
    threshold = 0.0005
    future_returns = df_features['close'].shift(-5) / df_features['close'] - 1
    
    df_features['target'] = 0  # HOLD
    df_features.loc[future_returns > threshold, 'target'] = 1   # BUY
    df_features.loc[future_returns < -threshold, 'target'] = -1  # SELL
    
    df_features = df_features.dropna(subset=['target'])
    
    target_dist = df_features['target'].value_counts()
    buy_count = target_dist.get(1, 0)
    sell_count = target_dist.get(-1, 0)
    hold_count = target_dist.get(0, 0)
    total = len(df_features)
    
    logger.info(f"  BUY={buy_count} ({buy_count/total*100:.1f}%), SELL={sell_count} ({sell_count/total*100:.1f}%), HOLD={hold_count} ({hold_count/total*100:.1f}%)")
    
    # Check if distribution is broken
    if hold_count / total > 0.85:
        logger.warning(f"⚠️ WARNING: {hold_count/total*100:.1f}% HOLD - distribution might be unbalanced!")
    
    # STEP 4: Train/Test split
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
    
    # Remap labels for XGBoost: -1, 0, 1 -> 0, 1, 2
    label_mapping = {-1: 0, 0: 1, 1: 2}
    reverse_mapping = {0: -1, 1: 0, 2: 1}
    
    y_train_mapped = y_train.map(label_mapping)
    y_test_mapped = y_test.map(label_mapping)
    
    logger.info(f"  Train: {len(X_train)}, Test: {len(X_test)}, Features: {len(feature_cols)}")
    
    # Create scaler (for bot compatibility, even though XGBoost doesn't need scaling)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # STEP 5: Train XGBoost with LIGHT hyperparameter tuning
    logger.info("\n[5/5] Training XGBoost (optimized)...")
    
    # Reduced parameter grid for speed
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
        tree_method='hist',  # Faster algorithm
        n_jobs=4  # Limit CPU usage to 4 cores
    )
    
    # Use 3-fold CV instead of 5-fold (faster)
    tscv = TimeSeriesSplit(n_splits=3)
    
    # Reduced iterations: 10 instead of 30
    search = RandomizedSearchCV(
        base_model,
        param_distributions=param_dist,
        n_iter=10,  # FAST: 10 iterations x 3 folds = 30 fits (vs 150)
        cv=tscv,
        scoring='accuracy',
        n_jobs=2,  # Limit parallel jobs
        random_state=42,
        verbose=1
    )
    
    search.fit(X_train_scaled, y_train_mapped)
    
    best_model = search.best_estimator_
    logger.info(f"✅ Best CV accuracy: {search.best_score_:.4f}")
    
    # STEP 6: Evaluate
    logger.info("\n[6/6] Evaluating...")
    
    y_pred_mapped = best_model.predict(X_test_scaled)
    y_pred = pd.Series(y_pred_mapped).map(reverse_mapping).values
    
    accuracy = accuracy_score(y_test, y_pred)
    logger.info(f"  ✅ Test Accuracy: {accuracy:.4f}")
    
    print("\n" + classification_report(y_test, y_pred, target_names=['SELL', 'HOLD', 'BUY']))
    
    # Check if model is broken (predicting only HOLD)
    unique_predictions = np.unique(y_pred)
    if len(unique_predictions) == 1:
        logger.error(f"❌ MODEL BROKEN! Only predicting: {unique_predictions[0]}")
        return None
    
    # Save model
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    model_filename = f'{symbol}_v3_fast_{timestamp}.pkl'
    models_dir = os.path.join(script_dir, 'models')
    os.makedirs(models_dir, exist_ok=True)
    model_path = os.path.join(models_dir, model_filename)
    
    model_dict = {
        'model': best_model,  # Single model (bot compatible)
        'models': [best_model],  # Also as list for ensemble compatibility
        'feature_columns': feature_cols,  # Bot expects 'feature_columns'
        'feature_names': feature_cols,  # Also save as 'feature_names'
        'scaler': scaler,  # StandardScaler for bot compatibility
        'training_date': datetime.now().isoformat(),
        'threshold': threshold,
        'accuracies': {'xgboost': accuracy * 100},
        'best_params': search.best_params_,
        'symbol': symbol
    }
    
    joblib.dump(model_dict, model_path)
    logger.info(f"💾 Saved: {model_filename}")
    
    print(f"\n✅ {symbol} DONE! Accuracy: {accuracy*100:.2f}%\n")
    
    return accuracy


def main():
    """Main training loop"""
    
    # Load config
    config_path = os.path.join(script_dir, 'config', 'config.yaml')
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # Symbols to train
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'NZDUSD', 'USDCAD', 'XAUUSD']
    
    print("\n" + "="*80)
    print("🚀 FAST V3 MODEL TRAINING")
    print("="*80)
    print(f"📊 Symbols: {', '.join(symbols)}")
    print(f"⏱️  Estimated Time: ~45-60 minutes (optimized)")
    print(f"💻 CPU Usage: Limited to prevent freezing")
    print(f"📈 Threshold: 0.05% (5 pips) for balanced predictions")
    print("="*80 + "\n")
    
    input("Press ENTER to start...")
    
    results = {}
    
    for symbol in symbols:
        try:
            acc = train_fast(symbol, config)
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
    print("✅ TRAINING COMPLETE!")
    print("="*80 + "\n")


if __name__ == '__main__':
    main()

