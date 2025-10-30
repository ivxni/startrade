"""
Automatic Model Retraining
Retrains models with latest data weekly
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from src.auto_data_collector import AutoDataCollector
from src.trade_database import TradeDatabase
from src.adaptive_parameter_manager import AdaptiveParameterManager
from src.ultimate_features_v3 import UltimateFeatureEngineerV3
from src.ensemble_model import EnsembleModel
from sklearn.model_selection import train_test_split
import pandas as pd
import yaml
from datetime import datetime
import joblib


def retrain_model(symbol: str, config: dict) -> dict:
    """
    Retrain model for symbol
    
    Args:
        symbol: Trading symbol
        config: Configuration dictionary
        
    Returns:
        Training metrics
    """
    print(f"\n{'='*80}")
    print(f"RETRAINING MODEL: {symbol}")
    print(f"{'='*80}\n")
    
    # 1. Load latest data
    print(f"[1/6] Loading data...")
    from src.data_collector import DataCollector
    dc = DataCollector("data")
    
    # Find most recent 5m data file
    data_files = [f for f in os.listdir('data') if f.startswith(symbol) and '5m' in f and f.endswith('.csv')]
    
    if not data_files:
        print(f"❌ No data found for {symbol}")
        return {}
    
    latest_file = sorted(data_files)[-1]
    df = dc.load_data(os.path.join('data', latest_file))
    
    print(f"✅ Loaded {len(df)} bars from {latest_file}")
    
    # 2. Add V3 features
    print(f"[2/6] Calculating V3 features...")
    v3_engineer = UltimateFeatureEngineerV3(config)
    
    df = v3_engineer.add_all_features(df.tail(5000).copy(), symbol)  # Last 5000 bars
    
    print(f"✅ Features calculated: {len(df.columns)} columns")
    
    # 3. Create targets
    print(f"[3/6] Creating targets...")
    
    # Simple target: future returns
    df['future_return'] = df['close'].pct_change(5).shift(-5)  # 5 bars ahead
    
    # Map to classes
    df['target'] = 0  # HOLD
    df.loc[df['future_return'] > 0.001, 'target'] = 1  # BUY (>0.1% move)
    df.loc[df['future_return'] < -0.001, 'target'] = -1  # SELL (<-0.1% move)
    
    # Drop NaN
    df = df.dropna()
    
    if len(df) < 100:
        print(f"❌ Not enough data after processing: {len(df)} rows")
        return {}
    
    print(f"✅ Targets created: {len(df)} samples")
    
    # 4. Split features and target
    print(f"[4/6] Preparing training data...")
    
    # Exclude non-feature columns
    exclude_cols = ['target', 'future_return', 'open', 'high', 'low', 'close', 'volume']
    feature_cols = [col for col in df.columns if col not in exclude_cols]
    
    X = df[feature_cols]
    y = df['target']
    
    # Remap target to 0, 1, 2
    y = y.replace({-1: 0, 0: 1, 1: 2})
    
    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"✅ Train: {len(X_train)}, Test: {len(X_test)}")
    
    # 5. Train model
    print(f"[5/6] Training ensemble model...")
    
    ensemble = EnsembleModel(config)
    metrics = ensemble.train(X_train, y_train, X_test, y_test)
    
    print(f"✅ Training complete!")
    print(f"  Train Accuracy: {metrics.get('train_accuracy', 0)*100:.2f}%")
    print(f"  Test Accuracy: {metrics.get('test_accuracy', 0)*100:.2f}%")
    
    # 6. Save model
    print(f"[6/6] Saving model...")
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    model_filename = f"{symbol}_ultimate_v3_{timestamp}.pkl"
    model_path = os.path.join('models', model_filename)
    
    # Save everything
    model_package = {
        'model': ensemble,
        'scaler': ensemble.scaler,
        'feature_columns': feature_cols,
        'training_date': datetime.now().isoformat(),
        'train_accuracy': metrics.get('train_accuracy', 0),
        'test_accuracy': metrics.get('test_accuracy', 0),
        'training_samples': len(X_train),
        'test_samples': len(X_test),
        'symbol': symbol,
        'version': 'v3_ultimate'
    }
    
    joblib.dump(model_package, model_path)
    
    print(f"✅ Model saved: {model_filename}")
    
    # Save to database
    db = TradeDatabase()
    conn = __import__('sqlite3').connect(db.db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO model_performance (
            symbol, model_version, train_date, train_accuracy, test_accuracy,
            feature_count, training_samples, test_samples
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        symbol, 'v3_ultimate', datetime.now().isoformat(),
        metrics.get('train_accuracy', 0), metrics.get('test_accuracy', 0),
        len(feature_cols), len(X_train), len(X_test)
    ))
    
    conn.commit()
    conn.close()
    
    print(f"{'='*80}\n")
    
    return metrics


def main():
    """Main retraining function"""
    print("\n" + "="*80)
    print("AUTOMATIC MODEL RETRAINING")
    print("="*80 + "\n")
    
    # Load config
    with open('config/config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Symbols to retrain
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
    
    # Step 1: Collect latest data
    print("[STEP 1/4] Collecting latest data from MT5...")
    collector = AutoDataCollector()
    collector.collect_all_symbols(timeframe='5m', days_back=7)
    
    print("\n[STEP 2/4] Updating adaptive parameters...")
    db = TradeDatabase()
    apm = AdaptiveParameterManager(db)
    apm.update_all_symbols()
    
    # Step 3: Retrain models
    print("\n[STEP 3/4] Retraining models...")
    
    results = {}
    for symbol in symbols:
        try:
            metrics = retrain_model(symbol, config)
            results[symbol] = metrics
        except Exception as e:
            print(f"❌ Error training {symbol}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    # Step 4: Summary
    print("\n[STEP 4/4] Retraining Summary")
    print("="*80)
    
    for symbol, metrics in results.items():
        if metrics:
            print(f"\n{symbol}:")
            print(f"  Train Accuracy: {metrics.get('train_accuracy', 0)*100:.2f}%")
            print(f"  Test Accuracy: {metrics.get('test_accuracy', 0)*100:.2f}%")
    
    print("\n" + "="*80)
    print("✅ AUTOMATIC RETRAINING COMPLETE!")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()

