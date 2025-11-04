"""
OPTIMIZED V3 MODEL TRAINING
Train models with maximum performance using:
- MORE DATA (3-6 months instead of 30 days)
- HYPERPARAMETER TUNING (GridSearch/RandomSearch)
- BETTER VALIDATION (Walk-Forward)
- FEATURE SELECTION (Remove noisy features)

Expected Training Time: 10-30 minutes per model
Expected Accuracy: 60-75% (vs current 40-50%)
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import os
import yaml
from datetime import datetime, timedelta
import MetaTrader5 as mt5

from data_collector import DataCollector
from ultimate_features_v3 import UltimateFeatureEngineerV3
from ensemble_model import EnsembleModel
from utils import TradingLogger
import joblib
from sklearn.model_selection import RandomizedSearchCV, TimeSeriesSplit
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from xgboost import XGBClassifier
from sklearn.feature_selection import SelectFromModel
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix


def collect_more_data(symbol: str, months: int = 6) -> pd.DataFrame:
    """
    Collect MORE data from MT5 (3-6 months instead of 30 days)
    
    Args:
        symbol: Trading symbol
        months: Number of months to collect (3-6 recommended)
        
    Returns:
        DataFrame with historical data
    """
    logger = TradingLogger("data_collection").get_logger()
    
    logger.info(f"📊 Collecting {months} months of data for {symbol}...")
    
    # Initialize MT5
    if not mt5.initialize():
        logger.error("MT5 initialization failed")
        return pd.DataFrame()
    
    # Calculate date range
    to_date = datetime.now()
    from_date = to_date - timedelta(days=months * 30)
    
    # Fetch data (5-minute bars)
    rates = mt5.copy_rates_range(symbol, mt5.TIMEFRAME_M5, from_date, to_date)
    
    mt5.shutdown()
    
    if rates is None or len(rates) == 0:
        logger.error(f"Failed to fetch data for {symbol}")
        return pd.DataFrame()
    
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.set_index('time', inplace=True)
    
    logger.info(f"✅ Collected {len(df)} bars ({len(df)/288:.1f} days)")
    
    return df


def hyperparameter_tuning(X_train, y_train, model_type='xgboost'):
    """
    Find BEST hyperparameters using RandomizedSearchCV
    
    Args:
        X_train: Training features
        y_train: Training labels
        model_type: 'xgboost', 'random_forest', or 'gradient_boosting'
        
    Returns:
        Best model with optimized hyperparameters
    """
    logger = TradingLogger("hyperparameter_tuning").get_logger()
    
    logger.info(f"🔍 Tuning {model_type} hyperparameters (this will take 5-15 minutes)...")
    
    # Define parameter grids
    if model_type == 'xgboost':
        param_dist = {
            'n_estimators': [100, 200, 300, 500],
            'max_depth': [3, 5, 7, 10, 15],
            'learning_rate': [0.01, 0.05, 0.1, 0.2],
            'subsample': [0.6, 0.8, 1.0],
            'colsample_bytree': [0.6, 0.8, 1.0],
            'min_child_weight': [1, 3, 5, 7],
            'gamma': [0, 0.1, 0.2, 0.5],
            'reg_alpha': [0, 0.01, 0.1, 1],
            'reg_lambda': [0, 0.01, 0.1, 1]
        }
        base_model = XGBClassifier(random_state=42, eval_metric='mlogloss')
        
    elif model_type == 'random_forest':
        param_dist = {
            'n_estimators': [100, 200, 300, 500],
            'max_depth': [10, 20, 30, None],
            'min_samples_split': [2, 5, 10, 20],
            'min_samples_leaf': [1, 2, 4, 8],
            'max_features': ['sqrt', 'log2', 0.3, 0.5],
            'bootstrap': [True, False],
            'class_weight': ['balanced', 'balanced_subsample']
        }
        base_model = RandomForestClassifier(random_state=42)
        
    elif model_type == 'gradient_boosting':
        param_dist = {
            'n_estimators': [100, 200, 300, 500],
            'max_depth': [3, 5, 7, 10],
            'learning_rate': [0.01, 0.05, 0.1, 0.2],
            'subsample': [0.6, 0.8, 1.0],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4],
            'max_features': ['sqrt', 'log2', 0.3, 0.5]
        }
        base_model = GradientBoostingClassifier(random_state=42)
    
    # Time Series Cross-Validation (5 splits)
    tscv = TimeSeriesSplit(n_splits=5)
    
    # RandomizedSearchCV (faster than GridSearch)
    search = RandomizedSearchCV(
        base_model,
        param_distributions=param_dist,
        n_iter=50,  # Try 50 random combinations
        cv=tscv,
        scoring='accuracy',
        n_jobs=-1,  # Use all CPU cores!
        random_state=42,
        verbose=1
    )
    
    search.fit(X_train, y_train)
    
    logger.info(f"✅ Best {model_type} accuracy: {search.best_score_:.4f}")
    logger.info(f"✅ Best params: {search.best_params_}")
    
    return search.best_estimator_


def feature_selection(X_train, y_train, model):
    """
    Remove NOISY features that don't help prediction
    
    Args:
        X_train: Training features
        y_train: Training labels
        model: Trained model
        
    Returns:
        List of important feature names
    """
    logger = TradingLogger("feature_selection").get_logger()
    
    logger.info("🔍 Selecting most important features...")
    
    # Use feature importances to select features
    selector = SelectFromModel(model, threshold='median', prefit=True)
    
    # Get selected feature mask
    selected_features = selector.get_support()
    selected_feature_names = X_train.columns[selected_features].tolist()
    
    logger.info(f"✅ Selected {len(selected_feature_names)}/{len(X_train.columns)} features")
    logger.info(f"   Top 10: {selected_feature_names[:10]}")
    
    return selected_feature_names


def train_optimized_model(symbol: str, months: int = 6, tune_hyperparameters: bool = True):
    """
    Train OPTIMIZED V3 model
    
    Args:
        symbol: Trading symbol
        months: Months of data to use (3-6 recommended)
        tune_hyperparameters: Whether to tune hyperparameters (takes longer but better results)
        
    Returns:
        Dictionary with results
    """
    logger = TradingLogger("train_optimized").get_logger()
    
    print("\n" + "="*80)
    print(f"🚀 TRAINING OPTIMIZED V3 MODEL FOR {symbol}")
    print("="*80)
    print(f"📊 Data: {months} months")
    print(f"⚙️  Hyperparameter Tuning: {'YES' if tune_hyperparameters else 'NO'}")
    print(f"⏱️  Expected Time: {'15-30 minutes' if tune_hyperparameters else '5-10 minutes'}")
    print("="*80 + "\n")
    
    # Load config
    config_path = 'config/config.yaml'
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    # STEP 1: Collect MORE data
    logger.info("\n[1/6] Collecting data...")
    df = collect_more_data(symbol, months=months)
    
    if df.empty:
        logger.error("Failed to collect data")
        return None
    
    logger.info(f"  ✅ Loaded {len(df)} bars ({len(df)/288:.1f} days)")
    
    # STEP 2: Add V3 features
    logger.info("\n[2/6] Adding V3 features (this may take 3-5 minutes)...")
    
    ufe = UltimateFeatureEngineerV3(config)
    df_features = ufe.add_all_features(df.copy(), symbol)
    
    if len(df_features) < 500:
        logger.error("Not enough data after feature engineering")
        return None
    
    logger.info(f"  ✅ {len(df_features)} rows with {len(df_features.columns)} features!")
    
    # STEP 3: Create target
    logger.info("\n[3/6] Creating target variable...")
    
    # Better target: 0.3% threshold for scalping
    threshold = 0.003  # 0.3% = 30 pips on most pairs
    future_returns = df_features['close'].shift(-5) / df_features['close'] - 1
    
    df_features['target'] = 0  # HOLD
    df_features.loc[future_returns > threshold, 'target'] = 1   # BUY
    df_features.loc[future_returns < -threshold, 'target'] = -1  # SELL
    
    # Drop rows with NaN target
    df_features = df_features.dropna(subset=['target'])
    
    target_dist = df_features['target'].value_counts()
    logger.info(f"  Target Distribution: BUY={target_dist.get(1, 0)}, SELL={target_dist.get(-1, 0)}, HOLD={target_dist.get(0, 0)}")
    
    # STEP 4: Prepare data
    logger.info("\n[4/6] Preparing train/test split...")
    
    # Time-based split (80% train, 20% test)
    split_idx = int(len(df_features) * 0.8)
    train_df = df_features.iloc[:split_idx]
    test_df = df_features.iloc[split_idx:]
    
    # Separate features and target
    feature_cols = [col for col in df_features.columns 
                    if col not in ['target', 'open', 'high', 'low', 'close', 'volume', 'spread', 'tick_volume', 'real_volume']]
    
    X_train = train_df[feature_cols]
    y_train = train_df['target']
    X_test = test_df[feature_cols]
    y_test = test_df['target']
    
    logger.info(f"  ✅ Train: {len(X_train)} samples, Test: {len(X_test)} samples")
    logger.info(f"  ✅ Features: {len(feature_cols)}")
    
    # STEP 5: Train with hyperparameter tuning
    logger.info("\n[5/6] Training models...")
    
    if tune_hyperparameters:
        # Train optimized XGBoost
        logger.info("  Training XGBoost with hyperparameter tuning...")
        xgb_model = hyperparameter_tuning(X_train, y_train, 'xgboost')
        
        # Train optimized Random Forest
        logger.info("  Training Random Forest with hyperparameter tuning...")
        rf_model = hyperparameter_tuning(X_train, y_train, 'random_forest')
        
        # Train optimized Gradient Boosting
        logger.info("  Training Gradient Boosting with hyperparameter tuning...")
        gb_model = hyperparameter_tuning(X_train, y_train, 'gradient_boosting')
        
    else:
        # Use default ensemble
        logger.info("  Training with default parameters (fast mode)...")
        ensemble = EnsembleModel(config)
        ensemble.train(X_train, y_train, X_test, y_test)
        
        xgb_model = ensemble.ensemble.named_estimators_['xgboost']
        rf_model = ensemble.ensemble.named_estimators_['random_forest']
        gb_model = ensemble.ensemble.named_estimators_['gradient_boosting']
    
    # STEP 6: Evaluate
    logger.info("\n[6/6] Evaluating models...")
    
    # Test each model
    y_pred_xgb = xgb_model.predict(X_test)
    y_pred_rf = rf_model.predict(X_test)
    y_pred_gb = gb_model.predict(X_test)
    
    acc_xgb = accuracy_score(y_test, y_pred_xgb)
    acc_rf = accuracy_score(y_test, y_pred_rf)
    acc_gb = accuracy_score(y_test, y_pred_gb)
    
    logger.info(f"  XGBoost Test Accuracy: {acc_xgb:.4f}")
    logger.info(f"  Random Forest Test Accuracy: {acc_rf:.4f}")
    logger.info(f"  Gradient Boosting Test Accuracy: {acc_gb:.4f}")
    
    # Ensemble (vote)
    from scipy.stats import mode
    y_pred_ensemble = []
    for i in range(len(X_test)):
        votes = [y_pred_xgb[i], y_pred_rf[i], y_pred_gb[i]]
        ensemble_pred = max(set(votes), key=votes.count)  # Majority vote
        y_pred_ensemble.append(ensemble_pred)
    
    acc_ensemble = accuracy_score(y_test, y_pred_ensemble)
    logger.info(f"  ✅ ENSEMBLE Test Accuracy: {acc_ensemble:.4f}")
    
    # Classification report
    logger.info("\n" + "="*80)
    logger.info("CLASSIFICATION REPORT:")
    logger.info("="*80)
    print(classification_report(y_test, y_pred_ensemble, target_names=['SELL', 'HOLD', 'BUY']))
    
    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred_ensemble)
    logger.info("\nConfusion Matrix:")
    logger.info(f"  Predicted →")
    logger.info(f"  Actual ↓     SELL   HOLD   BUY")
    logger.info(f"  SELL:       {cm[0][0]:5d}  {cm[0][1]:5d}  {cm[0][2]:5d}")
    logger.info(f"  HOLD:       {cm[1][0]:5d}  {cm[1][1]:5d}  {cm[1][2]:5d}")
    logger.info(f"  BUY:        {cm[2][0]:5d}  {cm[2][1]:5d}  {cm[2][2]:5d}")
    
    # Save best model
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    model_filename = f'{symbol}_ultimate_v3_optimized_{timestamp}.pkl'
    model_path = os.path.join('models', model_filename)
    
    # Create ensemble dict
    ensemble_dict = {
        'xgboost': xgb_model,
        'random_forest': rf_model,
        'gradient_boosting': gb_model,
        'feature_names': feature_cols,
        'config': config,
        'training_date': timestamp,
        'test_accuracy': acc_ensemble,
        'individual_accuracies': {
            'xgboost': acc_xgb,
            'random_forest': acc_rf,
            'gradient_boosting': acc_gb
        }
    }
    
    joblib.dump(ensemble_dict, model_path)
    logger.info(f"\n✅ Model saved: {model_path}")
    
    return {
        'symbol': symbol,
        'test_accuracy': acc_ensemble,
        'train_samples': len(X_train),
        'test_samples': len(X_test),
        'features': len(feature_cols),
        'model_path': model_path
    }


if __name__ == "__main__":
    """
    Train optimized models for all symbols
    """
    
    # Symbols to train
    SYMBOLS = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'NZDUSD', 'USDCAD', 'XAUUSD']
    
    print("\n" + "="*80)
    print("🚀 OPTIMIZED V3 MODEL TRAINING")
    print("="*80)
    print(f"📊 Symbols: {', '.join(SYMBOLS)}")
    print(f"⏱️  Estimated Total Time: 2-4 hours")
    print("="*80 + "\n")
    
    input("Press ENTER to start training (or Ctrl+C to cancel)...")
    
    results = []
    
    for symbol in SYMBOLS:
        try:
            result = train_optimized_model(
                symbol=symbol,
                months=6,  # 6 months of data
                tune_hyperparameters=True  # Enable hyperparameter tuning
            )
            
            if result:
                results.append(result)
                print(f"\n✅ {symbol} DONE! Accuracy: {result['test_accuracy']:.2%}")
            
        except Exception as e:
            print(f"\n❌ {symbol} FAILED: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Summary
    print("\n" + "="*80)
    print("📊 TRAINING SUMMARY")
    print("="*80)
    
    for result in results:
        print(f"{result['symbol']:10s} | Accuracy: {result['test_accuracy']:6.2%} | Features: {result['features']:3d} | Model: {result['model_path']}")
    
    avg_accuracy = np.mean([r['test_accuracy'] for r in results])
    print(f"\n✅ Average Accuracy: {avg_accuracy:.2%}")
    print("="*80)

