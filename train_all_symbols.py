"""
Train models for all trading symbols
Creates separate optimized model for each pair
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

logger = TradingLogger("train_all").get_logger()

def train_symbol_model(symbol: str) -> str:
    """
    Train model for a specific symbol
    
    Args:
        symbol: Trading symbol (e.g. 'EURUSD', 'GBPUSD')
        
    Returns:
        Path to saved model or None
    """
    logger.info("="*80)
    logger.info(f"TRAINING MODEL FOR {symbol}")
    logger.info("="*80)
    
    # Initialize
    data_collector = DataCollector("data")
    engineer = FeatureEngineer({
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
        }
    })
    
    # Find best available data (prefer 5m, fallback to 1h, then 15m)
    data_files_5m = [f for f in os.listdir('data') 
                     if f.startswith(symbol) and '5m' in f]
    data_files_1h = [f for f in os.listdir('data') 
                     if f.startswith(symbol) and '1h' in f]
    data_files_15m = [f for f in os.listdir('data') 
                      if f.startswith(symbol) and '15m' in f]
    
    if data_files_5m:
        logger.info(f"Using 5m data (BEST for scalping)")
        df = data_collector.load_data(os.path.join('data', data_files_5m[-1]))
        timeframe = '5m'
    elif data_files_1h:
        logger.info(f"Using 1h data (fallback)")
        df = data_collector.load_data(os.path.join('data', data_files_1h[-1]))
        timeframe = '1h'
    elif data_files_15m:
        logger.info(f"Using 15m data (fallback)")
        df = data_collector.load_data(os.path.join('data', data_files_15m[-1]))
        timeframe = '15m'
    else:
        logger.error(f"No data found for {symbol}!")
        return None
    
    logger.info(f"Loaded {len(df)} bars of {symbol} {timeframe} data")
    
    # Add technical features
    logger.info("Calculating technical features...")
    df = engineer.add_all_features(df)
    logger.info(f"Features added: {len(df.columns)} columns")
    
    # Create target
    logger.info("Creating target variable...")
    forward_periods = 5 if timeframe == '5m' else (3 if timeframe == '15m' else 2)
    df['target'] = engineer.create_target(
        df, 
        forward_periods=forward_periods,
        threshold=0.0005,
        adaptive_threshold=True
    )
    
    # Clean data
    logger.info(f"Shape before cleaning: {df.shape}")
    df = df[df['target'].notna()]
    df = df.ffill().bfill().fillna(0)
    logger.info(f"Shape after cleaning: {df.shape}")
    
    if len(df) < 100:
        logger.error(f"Not enough data for {symbol} after cleaning!")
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
    model_name = f"{symbol}_scalping_{timeframe}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl"
    model_path = os.path.join('models', model_name)
    
    model_data = {
        'ensemble': ensemble.ensemble,
        'scaler': ensemble.scaler,
        'feature_columns': ensemble.feature_columns,
        'config': config,
        'symbol': symbol,
        'timeframe': timeframe,
        'metrics': metrics,  # Save training metrics!
        'train_distribution': dict(y_train.value_counts())  # Save class distribution
    }
    
    joblib.dump(model_data, model_path)
    logger.info(f"Model saved to {model_path}")
    
    logger.info("\n" + "="*80)
    logger.info(f"TRAINING COMPLETE FOR {symbol}!")
    logger.info("="*80)
    logger.info(f"Model saved: {model_path}")
    logger.info(f"Test Accuracy: {test_acc:.4f}")
    logger.info("="*80)
    
    return model_path

if __name__ == "__main__":
    print("="*80)
    print("TRAIN MODELS FOR ALL TRADING SYMBOLS")
    print("="*80)
    print("\nThis will train optimized models for:")
    print("  - EURUSD")
    print("  - GBPUSD")
    print("  - USDJPY")
    print("  - USDCAD")
    print("  - AUDUSD")
    print("  - NZDUSD")
    print("  - XAUUSD (Gold)")
    print("\nUsing best available data (5m preferred)")
    print("="*80)
    print()
    
    # Only train symbols that are enabled in config (USDJPY & XAUUSD deaktiviert wegen schlechter Performance)
    symbols = ['EURUSD', 'GBPUSD', 'USDCAD', 'AUDUSD', 'NZDUSD']
    trained_models = {}
    
    for i, symbol in enumerate(symbols, 1):
        print(f"\n[{i}/{len(symbols)}] Training {symbol}...")
        print("-"*80)
        
        model_path = train_symbol_model(symbol)
        
        if model_path:
            trained_models[symbol] = model_path
            print(f"\n[OK] {symbol} model trained successfully!")
        else:
            print(f"\n[ERROR] Failed to train {symbol} model!")
        
        print("-"*80)
    
    print("\n" + "="*80)
    print("ALL MODELS TRAINING COMPLETE!")
    print("="*80)
    print(f"\nSuccessfully trained: {len(trained_models)}/{len(symbols)} models")
    print("\nTrained models:")
    for symbol, path in trained_models.items():
        print(f"  ✓ {symbol}: {os.path.basename(path)}")
    
    if len(trained_models) == 0:
        print("\n[ERROR] No models were trained!")
        print("Make sure you have data for at least one symbol.")
        print("Run: python collect_5m_data.py")
    else:
        print("\n[SUCCESS] Models ready for Auto Trader!")
        print("\nNext step: Restart Auto Trader")
        print("  python auto_trader_mt5.py")
    
    print("="*80)

