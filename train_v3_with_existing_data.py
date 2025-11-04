"""
TRAIN V3 WITH EXISTING DATA + COLLECT MISSING
Uses existing 3-month data and collects additional 3 months to get 6 months total
"""

import sys
import os

# Add src/ to Python path (from project root)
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
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


def load_existing_data(symbol: str) -> pd.DataFrame:
    """
    Load existing CSV data from /data folder
    
    Args:
        symbol: Trading symbol
        
    Returns:
        DataFrame with historical data
    """
    logger = TradingLogger("data_loader").get_logger()
    
    # Find CSV files for this symbol (5m data)
    data_dir = os.path.join(script_dir, 'data')
    data_files = [f for f in os.listdir(data_dir) 
                 if f.startswith(symbol) and '5m' in f.lower() and f.endswith('.csv')]
    
    if not data_files:
        logger.warning(f"No existing data found for {symbol}")
        return pd.DataFrame()
    
    # Load the LONGEST file (most data)
    data_files.sort(key=lambda x: os.path.getsize(os.path.join(data_dir, x)), reverse=True)
    best_file = data_files[0]
    
    logger.info(f"📂 Loading existing data: {best_file}")
    
    df = pd.read_csv(os.path.join(data_dir, best_file))
    
    # Parse time column
    if 'time' in df.columns:
        df['time'] = pd.to_datetime(df['time'])
        df.set_index('time', inplace=True)
    elif 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.rename(columns={'timestamp': 'time'}, inplace=True)
        df.set_index('time', inplace=True)
    
    logger.info(f"  ✅ Loaded {len(df)} bars ({len(df)/288:.1f} days)")
    logger.info(f"  📅 Date Range: {df.index.min()} to {df.index.max()}")
    
    return df


def collect_additional_data(symbol: str, existing_df: pd.DataFrame, target_months: int = 6) -> pd.DataFrame:
    """
    Collect additional data to reach target_months total
    
    Args:
        symbol: Trading symbol
        existing_df: Existing DataFrame
        target_months: Target months of data (default 6)
        
    Returns:
        Combined DataFrame with old + new data
    """
    logger = TradingLogger("data_collector").get_logger()
    
    if existing_df.empty:
        # No existing data - collect all from scratch
        logger.info(f"📊 No existing data - collecting {target_months} months from scratch...")
        
        if not mt5.initialize():
            logger.error("MT5 initialization failed")
            return pd.DataFrame()
        
        to_date = datetime.now()
        from_date = to_date - timedelta(days=target_months * 30)
        
        rates = mt5.copy_rates_range(symbol, mt5.TIMEFRAME_M5, from_date, to_date)
        mt5.shutdown()
        
        if rates is None or len(rates) == 0:
            logger.error(f"Failed to fetch data for {symbol}")
            return pd.DataFrame()
        
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        
        logger.info(f"  ✅ Collected {len(df)} bars ({len(df)/288:.1f} days)")
        return df
    
    # Calculate how much data we have vs need
    existing_days = (existing_df.index.max() - existing_df.index.min()).days
    target_days = target_months * 30
    
    logger.info(f"📊 Existing: {existing_days} days | Target: {target_days} days")
    
    if existing_days >= target_days:
        logger.info(f"  ✅ Already have enough data!")
        return existing_df
    
    # Need to collect older data
    missing_days = target_days - existing_days
    logger.info(f"  📥 Collecting {missing_days} additional days...")
    
    if not mt5.initialize():
        logger.error("MT5 initialization failed")
        return existing_df
    
    # Collect data BEFORE existing data
    to_date = existing_df.index.min() - timedelta(days=1)
    from_date = to_date - timedelta(days=missing_days)
    
    rates = mt5.copy_rates_range(symbol, mt5.TIMEFRAME_M5, from_date, to_date)
    mt5.shutdown()
    
    if rates is None or len(rates) == 0:
        logger.warning(f"Could not collect additional data - using existing {existing_days} days")
        return existing_df
    
    # Combine old + new data
    new_df = pd.DataFrame(rates)
    new_df['time'] = pd.to_datetime(new_df['time'], unit='s')
    new_df.set_index('time', inplace=True)
    
    combined_df = pd.concat([new_df, existing_df]).sort_index()
    combined_df = combined_df[~combined_df.index.duplicated(keep='first')]  # Remove duplicates
    
    total_days = (combined_df.index.max() - combined_df.index.min()).days
    logger.info(f"  ✅ Total: {len(combined_df)} bars ({total_days} days)")
    
    return combined_df


def hyperparameter_tuning(X_train, y_train, model_type='xgboost'):
    """Tune hyperparameters (same as train_v3_optimized.py)"""
    logger = TradingLogger("hyperparameter_tuning").get_logger()
    
    logger.info(f"🔍 Tuning {model_type} hyperparameters...")
    
    if model_type == 'xgboost':
        param_dist = {
            'n_estimators': [100, 200, 300, 500],
            'max_depth': [3, 5, 7, 10, 15],
            'learning_rate': [0.01, 0.05, 0.1, 0.2],
            'subsample': [0.6, 0.8, 1.0],
            'colsample_bytree': [0.6, 0.8, 1.0],
            'min_child_weight': [1, 3, 5, 7],
            'gamma': [0, 0.1, 0.2, 0.5],
        }
        base_model = XGBClassifier(random_state=42, eval_metric='mlogloss')
        
    elif model_type == 'random_forest':
        param_dist = {
            'n_estimators': [100, 200, 300, 500],
            'max_depth': [10, 20, 30, None],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4],
            'max_features': ['sqrt', 'log2', 0.5],
        }
        base_model = RandomForestClassifier(random_state=42)
        
    else:  # gradient_boosting
        param_dist = {
            'n_estimators': [100, 200, 300, 500],
            'max_depth': [3, 5, 7, 10],
            'learning_rate': [0.01, 0.05, 0.1, 0.2],
            'subsample': [0.6, 0.8, 1.0],
            'min_samples_split': [2, 5, 10],
        }
        base_model = GradientBoostingClassifier(random_state=42)
    
    tscv = TimeSeriesSplit(n_splits=5)
    
    search = RandomizedSearchCV(
        base_model,
        param_distributions=param_dist,
        n_iter=30,  # 30 iterations (faster)
        cv=tscv,
        scoring='accuracy',
        n_jobs=-1,
        random_state=42,
        verbose=1
    )
    
    search.fit(X_train, y_train)
    
    logger.info(f"✅ Best accuracy: {search.best_score_:.4f}")
    
    return search.best_estimator_


def train_model_with_data(symbol: str, tune: bool = True):
    """
    Train model using existing + additional data
    
    Args:
        symbol: Trading symbol
        tune: Whether to tune hyperparameters
        
    Returns:
        Training results
    """
    logger = TradingLogger("train").get_logger()
    
    print("\n" + "="*80)
    print(f"🚀 TRAINING {symbol}")
    print("="*80)
    
    # Load config
    config_path = os.path.join(script_dir, 'config', 'config.yaml')
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # STEP 1: Load existing + collect missing data
    logger.info("\n[1/6] Loading data...")
    existing_df = load_existing_data(symbol)
    full_df = collect_additional_data(symbol, existing_df, target_months=6)
    
    if full_df.empty or len(full_df) < 1000:
        logger.error(f"Not enough data for {symbol}")
        return None
    
    # STEP 2: Add V3 features
    logger.info("\n[2/6] Adding V3 features (2-5 minutes)...")
    
    ufe = UltimateFeatureEngineerV3(config)
    df_features = ufe.add_all_features(full_df.copy(), symbol)
    
    logger.info(f"  ✅ {len(df_features)} rows with {len(df_features.columns)} features")
    
    # STEP 3: Create target
    logger.info("\n[3/6] Creating target...")
    
    # CRITICAL: Use VERY small threshold for 5-minute scalping!
    # 0.05% = 5 pips (aggressive scalping for M5 timeframe)
    threshold = 0.0005  # 0.05% for M5 scalping (5 pips)
    future_returns = df_features['close'].shift(-5) / df_features['close'] - 1
    
    df_features['target'] = 0  # HOLD
    df_features.loc[future_returns > threshold, 'target'] = 1   # BUY
    df_features.loc[future_returns < -threshold, 'target'] = -1  # SELL
    
    df_features = df_features.dropna(subset=['target'])
    
    target_dist = df_features['target'].value_counts()
    logger.info(f"  BUY={target_dist.get(1, 0)}, SELL={target_dist.get(-1, 0)}, HOLD={target_dist.get(0, 0)}")
    
    # STEP 4: Train/Test split
    logger.info("\n[4/6] Preparing data...")
    
    split_idx = int(len(df_features) * 0.8)
    train_df = df_features.iloc[:split_idx]
    test_df = df_features.iloc[split_idx:]
    
    feature_cols = [col for col in df_features.columns 
                    if col not in ['target', 'open', 'high', 'low', 'close', 'volume', 'spread', 'tick_volume', 'real_volume']]
    
    X_train = train_df[feature_cols]
    y_train = train_df['target']
    X_test = test_df[feature_cols]
    y_test = test_df['target']
    
    # CRITICAL: Remap labels for XGBoost (-1, 0, 1) -> (0, 1, 2)
    label_mapping = {-1: 0, 0: 1, 1: 2}
    reverse_mapping = {0: -1, 1: 0, 2: 1}
    
    y_train_mapped = y_train.map(label_mapping)
    y_test_mapped = y_test.map(label_mapping)
    
    logger.info(f"  Train: {len(X_train)}, Test: {len(X_test)}, Features: {len(feature_cols)}")
    
    # STEP 5: Train models
    logger.info("\n[5/6] Training models...")
    
    if tune:
        # XGBoost needs remapped labels (0, 1, 2)
        xgb_model = hyperparameter_tuning(X_train, y_train_mapped, 'xgboost')
        
        # Random Forest and Gradient Boosting can use original labels (-1, 0, 1)
        rf_model = hyperparameter_tuning(X_train, y_train, 'random_forest')
        gb_model = hyperparameter_tuning(X_train, y_train, 'gradient_boosting')
    else:
        # Simple training without tuning
        logger.info("  Training XGBoost (default)...")
        xgb_model = XGBClassifier(random_state=42, eval_metric='mlogloss')
        xgb_model.fit(X_train, y_train_mapped)  # XGBoost needs remapped labels
        
        logger.info("  Training Random Forest (default)...")
        rf_model = RandomForestClassifier(n_estimators=200, random_state=42)
        rf_model.fit(X_train, y_train)
        
        logger.info("  Training Gradient Boosting (default)...")
        gb_model = GradientBoostingClassifier(n_estimators=200, random_state=42)
        gb_model.fit(X_train, y_train)
    
    # STEP 6: Evaluate
    logger.info("\n[6/6] Evaluating...")
    
    # XGBoost predictions need to be remapped back (0, 1, 2) -> (-1, 0, 1)
    y_pred_xgb_mapped = xgb_model.predict(X_test)
    y_pred_xgb = pd.Series(y_pred_xgb_mapped).map(reverse_mapping).values
    
    # RF and GB predictions are already in correct format
    y_pred_rf = rf_model.predict(X_test)
    y_pred_gb = gb_model.predict(X_test)
    
    acc_xgb = accuracy_score(y_test, y_pred_xgb)
    acc_rf = accuracy_score(y_test, y_pred_rf)
    acc_gb = accuracy_score(y_test, y_pred_gb)
    
    logger.info(f"  XGBoost: {acc_xgb:.4f}")
    logger.info(f"  Random Forest: {acc_rf:.4f}")
    logger.info(f"  Gradient Boosting: {acc_gb:.4f}")
    
    # Ensemble
    y_pred_ensemble = []
    for i in range(len(X_test)):
        votes = [y_pred_xgb[i], y_pred_rf[i], y_pred_gb[i]]
        y_pred_ensemble.append(max(set(votes), key=votes.count))
    
    acc_ensemble = accuracy_score(y_test, y_pred_ensemble)
    logger.info(f"  ✅ ENSEMBLE: {acc_ensemble:.4f}")
    
    print("\n" + classification_report(y_test, y_pred_ensemble, target_names=['SELL', 'HOLD', 'BUY']))
    
    # Save model
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    model_filename = f'{symbol}_ultimate_v3_{timestamp}.pkl'
    models_dir = os.path.join(script_dir, 'models')
    os.makedirs(models_dir, exist_ok=True)  # Create models dir if not exists
    model_path = os.path.join(models_dir, model_filename)
    
    ensemble_dict = {
        'xgboost': xgb_model,
        'random_forest': rf_model,
        'gradient_boosting': gb_model,
        'feature_names': feature_cols,
        'config': config,
        'training_date': timestamp,
        'test_accuracy': acc_ensemble,
    }
    
    joblib.dump(ensemble_dict, model_path)
    logger.info(f"\n✅ Saved: {model_path}")
    
    return {
        'symbol': symbol,
        'accuracy': acc_ensemble,
        'samples': len(full_df),
        'model_path': model_path
    }


if __name__ == "__main__":
    """Train all symbols"""
    
    SYMBOLS = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'NZDUSD', 'USDCAD', 'XAUUSD']
    
    print("\n" + "="*80)
    print("🚀 V3 MODEL TRAINING (Using Existing Data + Collecting Missing)")
    print("="*80)
    print(f"📊 Symbols: {', '.join(SYMBOLS)}")
    print(f"⏱️  Estimated Time: 2-3 hours")
    print("="*80 + "\n")
    
    input("Press ENTER to start...")
    
    results = []
    
    for symbol in SYMBOLS:
        try:
            result = train_model_with_data(symbol, tune=True)
            if result:
                results.append(result)
                print(f"\n✅ {symbol} DONE! Accuracy: {result['accuracy']:.2%}\n")
        except Exception as e:
            print(f"\n❌ {symbol} FAILED: {e}\n")
            import traceback
            traceback.print_exc()
    
    # Summary
    print("\n" + "="*80)
    print("📊 SUMMARY")
    print("="*80)
    
    for r in results:
        print(f"{r['symbol']:10s} | Accuracy: {r['accuracy']:6.2%} | Model: {r['model_path']}")
    
    if results:
        avg = np.mean([r['accuracy'] for r in results])
        print(f"\n✅ Average Accuracy: {avg:.2%}")
    
    print("="*80)

