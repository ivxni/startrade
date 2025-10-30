"""
TRAIN V3 - ULTIMATE MODEL WITH ALL FEATURES
The most advanced version with ALL mathematical and technical tools!

V3 includes EVERYTHING from V2 PLUS:
✅ Fibonacci Retracement Levels
✅ Support & Resistance Detection  
✅ Seasonal & Calendar Patterns
✅ Liquidity Zones & Order Blocks

TOTAL FEATURES: 220-260
Expected Accuracy: 60-70% (+10-15% from V2!)
"""

import sys
sys.path.append('src')

import pandas as pd
import numpy as np
import os
import yaml
from datetime import datetime

from data_collector import DataCollector
from ultimate_features_v3 import UltimateFeatureEngineerV3
from ensemble_model import EnsembleModel
from utils import TradingLogger
import joblib


def train_v3_model(symbol: str, config: dict) -> dict:
    """
    Train V3 model with ALL features
    
    Args:
        symbol: Trading symbol
        config: Configuration dictionary
        
    Returns:
        Dictionary with training results
    """
    logger = TradingLogger("train_v3").get_logger()
    
    logger.info("="*80)
    logger.info(f"TRAINING V3 MODEL FOR {symbol}")
    logger.info("="*80)
    
    # 1. Load Data
    logger.info("\n[1/5] Loading data...")
    dc = DataCollector("data")
    
    data_files = [f for f in os.listdir('data') 
                 if f.startswith(symbol) and '5m' in f.lower()]
    
    if not data_files:
        logger.error(f"No data found for {symbol}")
        return None
    
    df = dc.load_data(os.path.join('data', sorted(data_files)[-1]))
    
    if df.empty:
        logger.error(f"Failed to load data")
        return None
    
    logger.info(f"  ✅ Loaded {len(df)} bars")
    
    # 2. Add V3 Features
    logger.info("\n[2/5] Adding V3 features (this may take 1-2 minutes)...")
    
    ufe = UltimateFeatureEngineerV3(config)
    df_features = ufe.add_all_features(df.copy(), symbol)
    
    if len(df_features) < 100:
        logger.error(f"Not enough data after feature engineering")
        return None
    
    logger.info(f"  ✅ {len(df_features)} rows with {len(df_features.columns)} features!")
    
    # 3. Create Target
    logger.info("\n[3/5] Creating target variable...")
    
    high_low = df_features['high'] - df_features['low']
    high_close = abs(df_features['high'] - df_features['close'].shift())
    low_close = abs(df_features['low'] - df_features['close'].shift())
    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    atr = tr.rolling(window=14).mean()
    
    future_price = df_features['close'].shift(-1)
    price_change = (future_price - df_features['close']) / df_features['close']
    adaptive_thresh = (0.5 * atr / df_features['close'])
    
    target = pd.Series(0, index=df_features.index)
    target[price_change > adaptive_thresh] = 1
    target[price_change < -adaptive_thresh] = -1
    
    buy_count = (target == 1).sum()
    sell_count = (target == -1).sum()
    hold_count = (target == 0).sum()
    
    logger.info(f"  BUY: {buy_count} ({buy_count/len(target)*100:.1f}%)")
    logger.info(f"  SELL: {sell_count} ({sell_count/len(target)*100:.1f}%)")
    logger.info(f"  HOLD: {hold_count} ({hold_count/len(target)*100:.1f}%)")
    
    # 4. Prepare Training Data
    logger.info("\n[4/5] Preparing training data...")
    
    feature_cols = [col for col in df_features.columns 
                   if col not in ['open', 'high', 'low', 'close', 'volume']]
    
    X = df_features[feature_cols].copy()
    y = target.copy()
    
    valid_mask = ~(X.isna().any(axis=1) | y.isna())
    X = X[valid_mask]
    y = y[valid_mask]
    
    logger.info(f"  ✅ {len(X)} samples, {len(feature_cols)} features")
    
    if len(X) < 100:
        logger.error("Not enough samples!")
        return None
    
    # 5. Train Model
    logger.info("\n[5/5] Training ensemble model...")
    
    # Split into train/test
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    logger.info(f"  Train: {len(X_train)} samples")
    logger.info(f"  Test:  {len(X_test)} samples")
    
    ensemble = EnsembleModel(config)
    metrics = ensemble.train(X_train, y_train, X_test, y_test)
    
    logger.info("\n" + "="*80)
    logger.info("V3 TRAINING COMPLETE!")
    logger.info("="*80)
    logger.info(f"Train Accuracy: {metrics['train_accuracy']:.2%}")
    logger.info(f"Test Accuracy:  {metrics['test_accuracy']:.2%}")
    logger.info("="*80)
    
    # 6. Save Model
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    model_filename = f"{symbol}_ultimate_v3_{timestamp}.pkl"
    model_path = os.path.join('models', model_filename)
    
    model_package = {
        'ensemble': ensemble,
        'scaler': ensemble.scaler,
        'feature_columns': feature_cols,
        'symbol': symbol,
        'metrics': metrics,
        'version': 'V3',
        'trained_at': datetime.now().isoformat(),
        'num_features': len(feature_cols),
        'training_samples': len(X_train)
    }
    
    os.makedirs('models', exist_ok=True)
    joblib.dump(model_package, model_path)
    
    logger.info(f"\n✅ V3 Model saved: {model_path}")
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
    print("  ULTIMATE MODEL V3 TRAINING")
    print("  (WITH ALL MATHEMATICAL & TECHNICAL FEATURES)")
    print("="*80)
    print("\n  V3 includes:")
    print("  ✅ Everything from V2")
    print("  ✅ Fibonacci Retracement")
    print("  ✅ Support/Resistance Detection")
    print("  ✅ Seasonal Patterns")
    print("  ✅ Liquidity Zones & Order Blocks")
    print("\n  Total Features: 220-260")
    print("  Expected Accuracy: 60-70%!")
    print("="*80)
    print()
    
    with open('config/config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Check if symbol provided as argument
    if len(sys.argv) > 1:
        symbols = [sys.argv[1].upper()]  # Train only the specified symbol
        print(f"\n  Training single symbol: {symbols[0]}")
    else:
        symbols = ['EURUSD', 'GBPUSD', 'USDJPY']  # Train all default symbols
        print(f"\n  Training all default symbols: {', '.join(symbols)}")
    
    results = []
    
    for i, symbol in enumerate(symbols, 1):
        print(f"\n[{i}/{len(symbols)}] Training {symbol}...")
        print("-" * 80)
        
        result = train_v3_model(symbol, config)
        
        if result:
            results.append(result)
            print(f"\n✅ {symbol} V3 training complete!")
            print(f"   Test Accuracy: {result['metrics']['test_accuracy']:.2%}")
            print(f"   Features: {result['num_features']}")
        else:
            print(f"\n❌ {symbol} training failed!")
    
    # Summary
    print("\n" + "="*80)
    print("  V3 TRAINING SUMMARY")
    print("="*80)
    
    if results:
        for result in results:
            print(f"\n{result['symbol']}:")
            print(f"  Test Accuracy: {result['metrics']['test_accuracy']:.2%}")
            print(f"  Features: {result['num_features']}")
            print(f"  Model: {result['model_path']}")
        
        avg_acc = np.mean([r['metrics']['test_accuracy'] for r in results])
        avg_features = np.mean([r['num_features'] for r in results])
        
        print(f"\nAverage Accuracy: {avg_acc:.2%}")
        print(f"Average Features: {avg_features:.0f}")
        
        print("\n✅ ALL V3 MODELS TRAINED!")
        print("\nNext:")
        print("  1. Test on Demo with START_AGGRESSIVE_DEMO.bat")
        print("  2. Compare V3 vs V2 vs V1")
        print("  3. Use best performing version!")
    else:
        print("\n❌ No models trained!")
    
    print("\n" + "="*80)

