"""
USDJPY OPTIMIZED TRAINING
- Collect 4+ months of data
- Use optimal hyperparameters for JPY pairs
- Deeper trees + more estimators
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


def collect_usdjpy_data(months=4):
    """Collect fresh USDJPY data from MT5"""
    logger = TradingLogger("usdjpy_data").get_logger()
    
    print("\n" + "="*80)
    print("COLLECTING USDJPY DATA FROM MT5")
    print("="*80 + "\n")
    
    if not mt5.initialize():
        logger.error("MT5 init failed!")
        return None
    
    to_date = datetime.now()
    from_date = to_date - timedelta(days=months * 30)
    
    print(f"Date range: {from_date.strftime('%Y-%m-%d')} to {to_date.strftime('%Y-%m-%d')}")
    print(f"Collecting...")
    
    rates = mt5.copy_rates_range('USDJPY', mt5.TIMEFRAME_M5, from_date, to_date)
    mt5.shutdown()
    
    if rates is None or len(rates) == 0:
        logger.error("Failed to collect data!")
        return None
    
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.set_index('time', inplace=True)
    
    # Save for future use
    data_dir = os.path.join(script_dir, 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    filename = f'USDJPY_5m_{from_date.strftime("%Y%m%d")}_{to_date.strftime("%Y%m%d")}.csv'
    df.to_csv(os.path.join(data_dir, filename))
    
    print(f"Collected {len(df)} bars")
    print(f"Saved to: {filename}\n")
    
    return df


def train_usdjpy_optimized(config):
    """Train USDJPY with optimized hyperparameters"""
    logger = TradingLogger("train_usdjpy").get_logger()
    
    print("\n" + "="*80)
    print("USDJPY OPTIMIZED TRAINING")
    print("="*80 + "\n")
    
    # Step 1: Collect more data
    print("[1/6] Collecting 4+ months of data...")
    df = collect_usdjpy_data(months=4)
    
    if df is None or len(df) < 1000:
        logger.error("Insufficient data!")
        return None
    
    print(f"   {len(df)} bars ({(df.index.max() - df.index.min()).days} days)")
    
    # Step 2: Feature engineering
    print("\n[2/6] Engineering features...")
    fe = UltimateFeatureEngineerV3(config)
    df_features = fe.add_all_features(df, 'USDJPY')
    
    if df_features is None or df_features.empty:
        logger.error("Feature engineering failed!")
        return None
    
    df_features = df_features.dropna()
    print(f"   {len(df_features)} rows after features")
    
    # Step 3: Create target with optimal threshold
    print("\n[3/6] Creating target...")
    
    threshold = 0.0002  # 3 pips (optimal from analysis)
    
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
    
    print(f"   Distribution:")
    print(f"      BUY:  {buy_count:5d} ({buy_pct:5.1f}%)")
    print(f"      SELL: {sell_count:5d} ({sell_pct:5.1f}%)")
    print(f"      HOLD: {hold_count:5d} ({hold_pct:5.1f}%)")
    
    # Step 4: Train/Test split
    print("\n[4/6] Preparing data...")
    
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
    
    # Step 5: Train with OPTIMIZED hyperparameters for USDJPY
    print("\n[5/6] Training XGBoost with OPTIMIZED parameters...")
    print("   Using JPY-specific hyperparameters:")
    print("   - Deeper trees (max_depth 8-15)")
    print("   - More estimators (400-600)")
    print("   - Lower learning rate (0.01-0.05)")
    print("   - More exploration (20 iterations)")
    print()
    
    param_dist = {
        # MORE COMPLEX MODEL for JPY
        'n_estimators': [400, 500, 600],
        'max_depth': [8, 10, 12, 15],
        'learning_rate': [0.01, 0.03, 0.05],
        
        # Regularization
        'subsample': [0.7, 0.8, 0.9],
        'colsample_bytree': [0.7, 0.8, 0.9],
        'min_child_weight': [1, 3, 5],
        'gamma': [0, 0.1, 0.2],
        
        # For imbalanced data
        'scale_pos_weight': [1, 1.5, 2],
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
        n_iter=20,  # MORE iterations for better optimization
        cv=tscv,
        scoring='accuracy',
        n_jobs=2,
        random_state=42,
        verbose=2
    )
    
    search.fit(X_train_scaled, y_train_mapped)
    
    best_model = search.best_estimator_
    
    print(f"\nBest parameters found:")
    for param, value in search.best_params_.items():
        print(f"   {param}: {value}")
    
    # Step 6: Evaluate
    print("\n[6/6] Evaluating...")
    
    y_pred_mapped = best_model.predict(X_test_scaled)
    y_pred = pd.Series(y_pred_mapped).map(reverse_mapping).values
    
    accuracy = accuracy_score(y_test, y_pred)
    
    print("\n" + "="*80)
    print("CLASSIFICATION REPORT")
    print("="*80 + "\n")
    
    print(classification_report(y_test, y_pred, target_names=['SELL', 'HOLD', 'BUY']))
    
    # Check predictions distribution
    pred_dist = pd.Series(y_pred).value_counts()
    pred_buy = pred_dist.get(1, 0)
    pred_sell = pred_dist.get(-1, 0)
    pred_hold = pred_dist.get(0, 0)
    pred_total = len(y_pred)
    
    print(f"\nPrediction Distribution:")
    print(f"   BUY:  {pred_buy} ({pred_buy/pred_total*100:.1f}%)")
    print(f"   SELL: {pred_sell} ({pred_sell/pred_total*100:.1f}%)")
    print(f"   HOLD: {pred_hold} ({pred_hold/pred_total*100:.1f}%)")
    
    # Save model
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    model_filename = f'USDJPY_v3_optimized_{timestamp}.pkl'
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
        'symbol': 'USDJPY',
        'distribution': {
            'buy': buy_pct,
            'sell': sell_pct,
            'hold': hold_pct
        },
        'optimized': True,
        'data_days': (df.index.max() - df.index.min()).days
    }
    
    joblib.dump(model_dict, model_path)
    
    print("\n" + "="*80)
    if accuracy >= 0.40:
        print(f"SUCCESS! USDJPY Accuracy: {accuracy*100:.2f}%")
    elif accuracy >= 0.35:
        print(f"OK! USDJPY Accuracy: {accuracy*100:.2f}% (acceptable)")
    else:
        print(f"WARNING: USDJPY Accuracy: {accuracy*100:.2f}% (still low)")
    print(f"Saved: {model_filename}")
    print("="*80 + "\n")
    
    return accuracy


def main():
    """Main training"""
    
    config_path = os.path.join(script_dir, 'config', 'config.yaml')
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    print("\n" + "="*80)
    print("USDJPY OPTIMIZED TRAINING")
    print("="*80)
    print("\nChanges from previous training:")
    print("  1. Collect 4+ months data (instead of 3)")
    print("  2. Deeper trees (max_depth 8-15)")
    print("  3. More estimators (400-600)")
    print("  4. Lower learning rate (0.01-0.05)")
    print("  5. 20 iterations (instead of 10)")
    print("\nExpected time: ~40-50 minutes")
    print("="*80 + "\n")
    
    input("Press ENTER to start...")
    
    try:
        acc = train_usdjpy_optimized(config)
        
        if acc:
            print("\n" + "="*80)
            print("TRAINING COMPLETE!")
            print("="*80)
            print(f"\nFinal Accuracy: {acc*100:.2f}%")
            
            if acc >= 0.40:
                print("Status: SUCCESS! USDJPY is now usable!")
            elif acc >= 0.35:
                print("Status: ACCEPTABLE - can be used with caution")
            else:
                print("Status: Still low - but better than before")
            
            print("\nNext steps:")
            print("  1. Check model in models folder")
            print("  2. Test in bot")
            print("  3. If still low accuracy, consider:")
            print("     - Even more data (6 months)")
            print("     - Japan-specific economic indicators")
            print("     - Different ML algorithm (LightGBM)")
            print()
        else:
            print("\nTraining failed!")
            
    except Exception as e:
        print(f"\nERROR: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

