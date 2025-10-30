"""
Train Scalping Model for Auto Trading
Uses 1h data (preferred for more history) or 5m data (fallback)
Only uses Technical Features (no Multi-Asset/Macro/Sentiment)
Perfect for Auto Trader MT5
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import os
from datetime import datetime
from sklearn.model_selection import train_test_split

from data_collector import DataCollector
from feature_engineer import FeatureEngineer
from ensemble_model import EnsembleModel
from utils import TradingLogger

logger = TradingLogger("train_scalping").get_logger()

def train_scalping_model(symbol: str = 'EURUSD'):
    """
    Train scalping model with ONLY technical features
    """
    logger.info("="*80)
    logger.info("TRAINING SCALPING MODEL FOR AUTO TRADER")
    logger.info("="*80)
    logger.info(f"Symbol: {symbol}")
    logger.info("Features: Technical ONLY (no Multi-Asset/Macro/Sentiment)")
    logger.info("Timeframe: 5 minutes")
    logger.info("="*80)
    
    # Load data
    data_collector = DataCollector("data")
    engineer = FeatureEngineer({
        'indicators': {
            'rsi_period': 14,
            'bb_period': 20,
            'ema_periods': [9, 21, 50],
            'use_adx': True
        },
        'features': {
            'use_multi_asset': False,  # DISABLE
            'use_macro': False,         # DISABLE
            'use_sentiment': False,     # DISABLE
            'use_time_features': True,
            'use_patterns': True,
            'use_regime_detection': True
        }
    })
    
    # Find best available data (prefer 1h for more history, fallback to 5m)
    data_files_1h = [f for f in os.listdir('data') 
                     if f.startswith(symbol) and '1h' in f]
    data_files_5m = [f for f in os.listdir('data') 
                     if f.startswith(symbol) and '5m' in f]
    
    if data_files_1h:
        logger.info("Using 1h data (more historical data available)")
        df = data_collector.load_data(os.path.join('data', data_files_1h[-1]))
    elif data_files_5m:
        logger.info("Using 5m data (less historical data)")
        df = data_collector.load_data(os.path.join('data', data_files_5m[-1]))
    else:
        logger.error(f"No data found for {symbol}!")
        logger.error("Run: python collect_historical_data.py")
        return None
    timeframe = '1h' if data_files_1h else '5m'
    logger.info(f"Loaded {len(df)} bars of {symbol} {timeframe} data")
    
    # Add technical features
    logger.info("Calculating technical features...")
    df = engineer.add_all_features(df)
    logger.info(f"Features added: {len(df.columns)} columns")
    
    # Create target
    logger.info("Creating target variable...")
    df['target'] = engineer.create_target(
        df, 
        forward_periods=5,  # 5 bars ahead for 5m = 25 minutes
        threshold=0.0005,
        adaptive_threshold=True
    )
    
    # Clean data
    logger.info(f"Shape before cleaning: {df.shape}")
    df = df[df['target'].notna()]
    df = df.ffill().bfill().fillna(0)
    logger.info(f"Shape after cleaning: {df.shape}")
    
    if len(df) < 100:
        logger.error("Not enough data after cleaning!")
        return None
    
    # Prepare features
    feature_cols = [col for col in df.columns if col not in ['target']]
    X = df[feature_cols]
    y = df['target']
    
    logger.info(f"\nTraining data: {len(X)} samples, {len(X.columns)} features")
    logger.info(f"Target distribution:\n{y.value_counts()}")
    
    # Split data
    test_size = 0.2
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, shuffle=False
    )
    
    logger.info(f"\nTrain: {len(X_train)} samples")
    logger.info(f"Test: {len(X_test)} samples")
    
    # Train Ensemble Model
    logger.info("\n" + "="*80)
    logger.info("TRAINING ENSEMBLE MODEL (XGBoost + RF + GB)")
    logger.info("="*80)
    
    config = {
        'paths': {'models_dir': 'models'}
    }
    
    ensemble = EnsembleModel(config)
    
    logger.info("Training ensemble...")
    metrics = ensemble.train(X_train, y_train, X_test, y_test)
    
    # Get accuracy
    test_acc = metrics.get('test_accuracy', 0) if metrics else 0
    
    # Save model
    import joblib
    os.makedirs('models', exist_ok=True)
    model_name = f"{symbol}_scalping_5m_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
    model_path = os.path.join('models', model_name)
    
    model_data = {
        'ensemble': ensemble.ensemble,
        'scaler': ensemble.scaler,
        'feature_columns': ensemble.feature_columns,
        'config': config
    }
    
    joblib.dump(model_data, model_path)
    logger.info(f"Model saved to {model_path}")
    
    logger.info("\n" + "="*80)
    logger.info("TRAINING COMPLETE!")
    logger.info("="*80)
    logger.info(f"Model saved: {model_path}")
    logger.info(f"Test Accuracy: {test_acc:.4f}")
    if metrics and 'individual_accuracies' in metrics:
        logger.info(f"\nIndividual Model Accuracies:")
        for name, acc in metrics['individual_accuracies'].items():
            logger.info(f"  {name}: {acc:.4f}")
    logger.info("="*80)
    
    return model_path

if __name__ == "__main__":
    print("="*80)
    print("TRAIN SCALPING MODEL FOR AUTO TRADER")
    print("="*80)
    print("\nThis will train a NEW model specifically for 5m scalping")
    print("with ONLY technical features (no Multi-Asset/Macro/Sentiment)")
    print("\nExpected:")
    print("  - Training Time: 1-2 minutes")
    print("  - Features: ~65 technical indicators")
    print("  - Accuracy: 55-65%")
    print("  - Perfect for Auto Trader MT5!")
    print("="*80)
    print()
    
    print("\nStarting training...")
    model_path = train_scalping_model('EURUSD')
    
    if model_path:
        print("\n" + "="*80)
        print("[SUCCESS] MODEL READY FOR AUTO TRADER!")
        print("="*80)
        print(f"\nModel saved to: {model_path}")
        print("\nNext steps:")
        print("  1. The Auto Trader will automatically use the newest model")
        print("  2. Or edit auto_trader_mt5.py to specify this model")
        print("  3. Restart: python auto_trader_mt5.py")
        print("\nYour bot is now ready with the correct model!")
        print("="*80)
    else:
        print("\n[ERROR] Training failed. Check logs above.")

