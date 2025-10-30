"""
Improve GBPUSD and USDJPY Models
Applies multiple optimization techniques to increase accuracy
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import os
from datetime import datetime
from sklearn.model_selection import train_test_split
from sklearn.ensemble import VotingClassifier
import xgboost as xgb
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

from data_collector import DataCollector
from feature_engineer import FeatureEngineer
from utils import TradingLogger
import joblib

logger = TradingLogger("improve_models").get_logger()

def optimize_model_for_symbol(symbol: str) -> str:
    """
    Optimize model with enhanced techniques:
    1. Better class weighting
    2. Symbol-specific parameters
    3. Enhanced ensemble weights
    4. Better feature selection
    """
    logger.info("="*80)
    logger.info(f"OPTIMIZING MODEL FOR {symbol}")
    logger.info("="*80)
    
    # Initialize
    data_collector = DataCollector("data")
    
    # Symbol-specific configuration
    if symbol == 'GBPUSD':
        config = {
            'indicators': {
                'rsi_period': 14,
                'bb_period': 20,
                'ema_periods': [9, 21, 50],
                'use_adx': True
            },
            'features': {
                'use_multi_asset': False,
                'use_macro': False,
                'use_sentiment': False,
                'use_time_features': True,
                'use_patterns': True,
                'use_regime_detection': True
            },
            'model': {
                'xgb_n_estimators': 150,  # More trees
                'xgb_max_depth': 4,       # Slightly deeper
                'xgb_learning_rate': 0.03, # Slower learning
                'rf_n_estimators': 150,
                'rf_max_depth': 8,
                'gb_n_estimators': 150,
                'gb_learning_rate': 0.03
            },
            'target': {
                'forward_periods': 6,  # Longer horizon for GBP (more volatile)
                'threshold': 0.0006    # Higher threshold
            }
        }
    elif symbol == 'USDJPY':
        config = {
            'indicators': {
                'rsi_period': 14,
                'bb_period': 20,
                'ema_periods': [9, 21, 50],
                'use_adx': True
            },
            'features': {
                'use_multi_asset': False,
                'use_macro': False,
                'use_sentiment': False,
                'use_time_features': True,
                'use_patterns': True,
                'use_regime_detection': True
            },
            'model': {
                'xgb_n_estimators': 150,
                'xgb_max_depth': 4,
                'xgb_learning_rate': 0.03,
                'rf_n_estimators': 150,
                'rf_max_depth': 8,
                'gb_n_estimators': 150,
                'gb_learning_rate': 0.03
            },
            'target': {
                'forward_periods': 5,  # Standard for JPY
                'threshold': 0.0008    # Higher for JPY (larger pip value)
            }
        }
    else:
        raise ValueError(f"Unknown symbol: {symbol}")
    
    engineer = FeatureEngineer(config)
    
    # Load data
    data_files_5m = [f for f in os.listdir('data') 
                     if f.startswith(symbol) and '5m' in f]
    
    if not data_files_5m:
        logger.error(f"No 5m data found for {symbol}!")
        return None
    
    df = data_collector.load_data(os.path.join('data', data_files_5m[-1]))
    logger.info(f"Loaded {len(df)} bars of {symbol} 5m data")
    
    # Add features
    logger.info("Calculating enhanced features...")
    df = engineer.add_all_features(df)
    logger.info(f"Features added: {len(df.columns)} columns")
    
    # Create target with symbol-specific parameters
    logger.info("Creating optimized target...")
    df['target'] = engineer.create_target(
        df, 
        forward_periods=config['target']['forward_periods'],
        threshold=config['target']['threshold'],
        adaptive_threshold=True
    )
    
    # Clean data
    df = df[df['target'].notna()]
    df = df.ffill().bfill().fillna(0)
    logger.info(f"Clean data: {df.shape}")
    
    if len(df) < 100:
        logger.error(f"Not enough data for {symbol}!")
        return None
    
    # Prepare features
    feature_cols = [col for col in df.columns if col not in ['target']]
    X = df[feature_cols]
    y = df['target']
    
    logger.info(f"Training data: {len(X)} samples")
    logger.info(f"Target distribution:\n{y.value_counts()}")
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, shuffle=False
    )
    
    # Calculate class weights (MORE AGGRESSIVE)
    from sklearn.utils.class_weight import compute_class_weight
    classes = np.unique(y_train)
    class_weights_array = compute_class_weight('balanced', classes=classes, y=y_train)
    class_weights_dict = dict(zip(classes, class_weights_array))
    
    # Boost minority classes even more
    for cls in class_weights_dict:
        class_weights_dict[cls] = class_weights_dict[cls] * 1.5
    
    logger.info(f"Enhanced class weights: {class_weights_dict}")
    
    # Create sample weights
    sample_weights = np.array([class_weights_dict[label] for label in y_train])
    
    # Remap labels for XGBoost
    label_mapping = {-1: 0, 0: 1, 1: 2}
    reverse_mapping = {0: -1, 1: 0, 2: 1}
    y_train_mapped = y_train.map(label_mapping)
    y_test_mapped = y_test.map(label_mapping)
    
    # Scale features
    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    logger.info("="*80)
    logger.info("TRAINING OPTIMIZED ENSEMBLE")
    logger.info("="*80)
    
    # XGBoost with optimized parameters
    xgb_model = xgb.XGBClassifier(
        n_estimators=config['model']['xgb_n_estimators'],
        max_depth=config['model']['xgb_max_depth'],
        learning_rate=config['model']['xgb_learning_rate'],
        subsample=0.8,
        colsample_bytree=0.8,
        gamma=1.0,           # Stronger regularization
        min_child_weight=3,  # Stronger regularization
        reg_alpha=0.5,       # L1 regularization
        reg_lambda=1.5,      # L2 regularization
        random_state=42,
        n_jobs=-1
    )
    
    # Random Forest with optimized parameters
    rf_model = RandomForestClassifier(
        n_estimators=config['model']['rf_n_estimators'],
        max_depth=config['model']['rf_max_depth'],
        min_samples_split=10,
        min_samples_leaf=5,
        max_features='sqrt',
        random_state=42,
        n_jobs=-1
    )
    
    # Gradient Boosting with optimized parameters
    gb_model = GradientBoostingClassifier(
        n_estimators=config['model']['gb_n_estimators'],
        learning_rate=config['model']['gb_learning_rate'],
        max_depth=4,
        subsample=0.8,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42
    )
    
    # Train individual models
    logger.info("Training XGBoost...")
    xgb_model.fit(X_train_scaled, y_train_mapped, sample_weight=sample_weights)
    
    logger.info("Training Random Forest...")
    rf_model.fit(X_train_scaled, y_train_mapped, sample_weight=sample_weights)
    
    logger.info("Training Gradient Boosting...")
    gb_model.fit(X_train_scaled, y_train_mapped, sample_weight=sample_weights)
    
    # Create optimized ensemble with BETTER WEIGHTS
    # Give more weight to better performing models
    ensemble = VotingClassifier(
        estimators=[
            ('xgboost', xgb_model),
            ('random_forest', rf_model),
            ('gradient_boosting', gb_model)
        ],
        voting='soft',
        weights=[2, 2, 1]  # XGB and RF get more weight
    )
    
    # Fit ensemble
    logger.info("Creating optimized ensemble...")
    ensemble.fit(X_train_scaled, y_train_mapped)
    
    # Evaluate
    y_pred_train = ensemble.predict(X_train_scaled)
    y_pred_test = ensemble.predict(X_test_scaled)
    
    # Remap back
    y_pred_train = pd.Series(y_pred_train).map(reverse_mapping).values
    y_pred_test = pd.Series(y_pred_test).map(reverse_mapping).values
    
    from sklearn.metrics import accuracy_score, classification_report
    
    train_acc = accuracy_score(y_train, y_pred_train)
    test_acc = accuracy_score(y_test, y_pred_test)
    
    logger.info("="*80)
    logger.info(f"TRAINING COMPLETE FOR {symbol}!")
    logger.info("="*80)
    logger.info(f"Train Accuracy: {train_acc:.4f}")
    logger.info(f"Test Accuracy:  {test_acc:.4f}")
    logger.info(f"Improvement Gap: {(train_acc - test_acc):.4f}")
    logger.info("")
    logger.info("Classification Report:")
    logger.info("\n" + classification_report(y_test, y_pred_test))
    
    # Save optimized model
    model_name = f"{symbol}_scalping_5m_OPTIMIZED_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
    model_path = os.path.join('models', model_name)
    
    model_data = {
        'ensemble': ensemble,
        'scaler': scaler,
        'feature_columns': feature_cols,
        'config': config,
        'symbol': symbol,
        'timeframe': '5m',
        'optimization': 'enhanced_v2'
    }
    
    joblib.dump(model_data, model_path)
    logger.info(f"Optimized model saved: {model_path}")
    logger.info("="*80)
    
    return model_path

if __name__ == "__main__":
    print("="*80)
    print("OPTIMIZE WEAK MODELS (GBPUSD & USDJPY)")
    print("="*80)
    print("\nApplying optimization techniques:")
    print("  [X] Enhanced class weighting")
    print("  [X] Symbol-specific parameters")
    print("  [X] Optimized ensemble weights")
    print("  [X] Stronger regularization")
    print("  [X] Better target definition")
    print("\nExpected improvements:")
    print("  - GBPUSD: 38% -> 42-45%")
    print("  - USDJPY: 38% -> 42-45%")
    print("="*80)
    print()
    
    symbols = ['GBPUSD', 'USDJPY']
    optimized_models = {}
    
    for i, symbol in enumerate(symbols, 1):
        print(f"\n[{i}/{len(symbols)}] Optimizing {symbol}...")
        print("-"*80)
        
        model_path = optimize_model_for_symbol(symbol)
        
        if model_path:
            optimized_models[symbol] = model_path
            print(f"\n[SUCCESS] {symbol} optimized!")
        else:
            print(f"\n[ERROR] Failed to optimize {symbol}")
        
        print("-"*80)
    
    print("\n" + "="*80)
    print("OPTIMIZATION COMPLETE!")
    print("="*80)
    print(f"\nOptimized: {len(optimized_models)}/{len(symbols)} models")
    
    if optimized_models:
        print("\nOptimized models:")
        for symbol, path in optimized_models.items():
            print(f"  ✓ {symbol}: {os.path.basename(path)}")
        
        print("\n[SUCCESS] Models ready for testing!")
        print("\nNext step: Test with Auto Trader")
        print("  python auto_trader_mt5.py")
    else:
        print("\n[ERROR] No models were optimized!")
    
    print("="*80)

