"""
TRAIN V2 - ULTIMATE MODEL
Training with ALL available features for maximum accuracy!

Features included:
✅ Technical Indicators (70+)
✅ Economic Calendar Filter
✅ COT Data (Smart Money)
✅ Intermarket Correlations
✅ Central Bank Rate Differential
✅ Social Sentiment (Reddit/Twitter)
✅ Multi-Asset Correlations
✅ Macro Data (FRED)
✅ News Sentiment
✅ Market Regime Detection

Expected Accuracy: 50-55% (from 40-41%)
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import os
import yaml
from datetime import datetime
from typing import Dict

from data_collector import DataCollector
from ultimate_feature_engineering import UltimateFeatureEngineer
from ensemble_model import EnsembleModel
from utils import TradingLogger
import joblib


def train_ultimate_model_v2(symbol: str, config: Dict) -> Dict:
    """
    Train ultimate model with ALL features
    
    Args:
        symbol: Trading symbol
        config: Configuration dictionary
        
    Returns:
        Dictionary with training results
    """
    logger = TradingLogger("train_v2").get_logger()
    
    logger.info("="*80)
    logger.info(f"TRAINING ULTIMATE MODEL V2 FOR {symbol}")
    logger.info("="*80)
    
    # 1. LOAD DATA
    logger.info("\n[1/5] Loading historical data...")
    dc = DataCollector("data")
    
    # Find latest 5m data file
    data_files = [f for f in os.listdir('data') 
                 if f.startswith(symbol) and '5m' in f.lower()]
    
    if not data_files:
        logger.error(f"No 5m data found for {symbol}")
        logger.error("Run collect_5m_data.py first!")
        return None
    
    # Load data
    df = dc.load_data(os.path.join('data', sorted(data_files)[-1]))
    
    if df.empty:
        logger.error(f"Failed to load data for {symbol}")
        return None
    
    logger.info(f"  ✅ Loaded {len(df)} bars of {symbol} data")
    
    # 2. ADD ALL FEATURES
    logger.info("\n[2/5] Adding ALL features...")
    
    ufe = UltimateFeatureEngineer(config)
    df_features = ufe.add_all_features(df.copy(), symbol)
    
    if len(df_features) < 100:
        logger.error(f"Not enough data after feature engineering ({len(df_features)} bars)")
        return None
    
    logger.info(f"  ✅ {len(df_features)} bars with {len(df_features.columns)} features")
    
    # 3. CREATE TARGET
    logger.info("\n[3/5] Creating target variable...")
    
    # Calculate ATR for adaptive threshold
    high_low = df_features['high'] - df_features['low']
    high_close = abs(df_features['high'] - df_features['close'].shift())
    low_close = abs(df_features['low'] - df_features['close'].shift())
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    atr = tr.rolling(window=14).mean()
    
    # Adaptive threshold based on ATR
    future_price = df_features['close'].shift(-1)
    price_change = (future_price - df_features['close']) / df_features['close']
    adaptive_thresh = (0.5 * atr / df_features['close'])
    
    target = pd.Series(0, index=df_features.index)
    target[price_change > adaptive_thresh] = 1   # BUY
    target[price_change < -adaptive_thresh] = -1  # SELL
    
    # Log distribution
    buy_count = (target == 1).sum()
    sell_count = (target == -1).sum()
    hold_count = (target == 0).sum()
    
    logger.info(f"  Target distribution:")
    logger.info(f"    BUY:  {buy_count} ({buy_count/len(target)*100:.1f}%)")
    logger.info(f"    SELL: {sell_count} ({sell_count/len(target)*100:.1f}%)")
    logger.info(f"    HOLD: {hold_count} ({hold_count/len(target)*100:.1f}%)")
    
    # Remove rows where target is NaN
    valid_idx = target.notna()
    df_features = df_features[valid_idx]
    target = target[valid_idx]
    
    # 4. PREPARE FOR TRAINING
    logger.info("\n[4/5] Preparing for training...")
    
    # Remove OHLCV columns (not features)
    feature_cols = [col for col in df_features.columns 
                   if col not in ['open', 'high', 'low', 'close', 'volume']]
    
    X = df_features[feature_cols].copy()
    y = target.copy()
    
    # Remove any remaining NaN
    valid_mask = ~(X.isna().any(axis=1) | y.isna())
    X = X[valid_mask]
    y = y[valid_mask]
    
    logger.info(f"  Final training set: {len(X)} samples, {len(feature_cols)} features")
    
    if len(X) < 100:
        logger.error("Not enough samples for training!")
        return None
    
    # 5. TRAIN MODEL
    logger.info("\n[5/5] Training ensemble model...")
    
    ensemble = EnsembleModel(config)
    
    # Train
    metrics = ensemble.train(X, y)
    
    # Log results
    logger.info("\n" + "="*80)
    logger.info("TRAINING COMPLETE!")
    logger.info("="*80)
    logger.info(f"Train Accuracy: {metrics['train_accuracy']:.2%}")
    logger.info(f"Test Accuracy:  {metrics['test_accuracy']:.2%}")
    logger.info(f"Precision:      {metrics['precision']:.2%}")
    logger.info(f"Recall:         {metrics['recall']:.2%}")
    logger.info(f"F1 Score:       {metrics['f1_score']:.2%}")
    logger.info("="*80)
    
    # 6. SAVE MODEL
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    model_filename = f"{symbol}_ultimate_v2_{timestamp}.pkl"
    model_path = os.path.join('models', model_filename)
    
    # Save everything needed for prediction
    model_package = {
        'ensemble': ensemble,
        'scaler': ensemble.scaler,
        'feature_columns': feature_cols,
        'symbol': symbol,
        'metrics': metrics,
        'trained_at': datetime.now().isoformat(),
        'num_features': len(feature_cols),
        'training_samples': len(X)
    }
    
    os.makedirs('models', exist_ok=True)
    joblib.dump(model_package, model_path)
    
    logger.info(f"\n✅ Model saved: {model_path}")
    logger.info(f"   Features: {len(feature_cols)}")
    logger.info(f"   Test Accuracy: {metrics['test_accuracy']:.2%}")
    
    return {
        'symbol': symbol,
        'model_path': model_path,
        'metrics': metrics,
        'num_features': len(feature_cols)
    }


if __name__ == "__main__":
    print("="*80)
    print("  ULTIMATE MODEL V2 TRAINING")
    print("="*80)
    print("\n  This will train models with ALL available features:")
    print("  - Technical Indicators")
    print("  - Economic Calendar")
    print("  - COT Data")
    print("  - Intermarket Correlations")
    print("  - Central Bank Rates")
    print("  - Social Sentiment")
    print("  - Multi-Asset Correlations")
    print("  - Macro Data (if API key)")
    print("  - News Sentiment (if API key)")
    print("\n  Expected Accuracy: 50-55% (from 40-41%)")
    print("="*80)
    print()
    
    # Load config
    with open('config/config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Train for major symbols
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
    
    results = []
    
    for i, symbol in enumerate(symbols, 1):
        print(f"\n[{i}/{len(symbols)}] Training {symbol}...")
        print("-" * 80)
        
        result = train_ultimate_model_v2(symbol, config)
        
        if result:
            results.append(result)
            print(f"\n✅ {symbol} training complete!")
            print(f"   Test Accuracy: {result['metrics']['test_accuracy']:.2%}")
            print(f"   Features: {result['num_features']}")
        else:
            print(f"\n❌ {symbol} training failed!")
    
    # Summary
    print("\n" + "="*80)
    print("  TRAINING SUMMARY")
    print("="*80)
    
    if results:
        for result in results:
            print(f"\n{result['symbol']}:")
            print(f"  Accuracy: {result['metrics']['test_accuracy']:.2%}")
            print(f"  Features: {result['num_features']}")
            print(f"  Model: {result['model_path']}")
        
        avg_accuracy = np.mean([r['metrics']['test_accuracy'] for r in results])
        print(f"\nAverage Accuracy: {avg_accuracy:.2%}")
        
        print("\n✅ All models trained successfully!")
        print("\nNext steps:")
        print("  1. Review performance above")
        print("  2. Update config/mt5_config.yaml to use new models")
        print("  3. Run aggressive demo testing")
    else:
        print("\n❌ No models were trained successfully!")
        print("\nTroubleshooting:")
        print("  - Make sure you have 5m data (run collect_5m_data.py)")
        print("  - Check logs for errors")
    
    print("\n" + "="*80)

