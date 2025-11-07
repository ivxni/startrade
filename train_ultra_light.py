"""
ULTRA-LIGHT TRAINING - Minimale Ressourcen
===========================================

NUR XGBOOST - Kein LSTM, Kein Ensemble!
Perfekt für schwache PCs oder schnelles Testing.
"""

import sys
import os
import gc
import numpy as np
import pandas as pd
import logging
from pathlib import Path
import pickle
import json

from src.data_collector import DataCollector
from src.data_sources.integrated_data_manager import IntegratedDataManager
from src.advanced_feature_engineer import AdvancedFeatureEngineer

import xgboost as xgb
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class UltraLightTrainer:
    """Ultra lightweight trainer - XGBoost only"""
    
    def __init__(self):
        self.data_collector = DataCollector()
        self.integrated_manager = IntegratedDataManager()
        self.feature_engineer = AdvancedFeatureEngineer()
    
    def prepare_data(self, symbol: str, timeframe: str = '1h') -> pd.DataFrame:
        """Load and prepare data"""
        logger.info(f"Loading {symbol} {timeframe}...")
        
        df = self.data_collector.load_data(symbol, timeframe=timeframe)
        if df is None or df.empty:
            raise ValueError(f"No data for {symbol}")
        
        logger.info(f"Loaded {len(df)} bars")
        
        # Features
        df = self.integrated_manager.get_enriched_market_data(symbol, df)
        df = self.feature_engineer.add_all_features(df)
        
        # Target
        df['target'] = (df['close'].shift(-2) - df['close']) * 10000
        
        df = df.dropna()
        logger.info(f"Final: {len(df)} rows, {len(df.columns)} features")
        
        return df
    
    def train_xgboost_only(self, symbol: str, timeframe: str = '1h'):
        """Train only XGBoost - fastest & most stable"""
        
        print("="*80)
        print(f"ULTRA-LIGHT TRAINING: {symbol} {timeframe}")
        print(f"MODEL: XGBoost ONLY")
        print("="*80)
        print()
        
        # Load data
        df = self.prepare_data(symbol, timeframe)
        
        # Remove strings
        string_cols = df.select_dtypes(include=['object']).columns.tolist()
        if string_cols:
            df = df.drop(columns=string_cols)
        
        # Features
        feature_cols = [col for col in df.columns if col not in ['target', 'time']]
        X = df[feature_cols]
        y = df['target']
        
        # Clean data
        X = X.replace([np.inf, -np.inf], np.nan).ffill().fillna(0)
        
        # Clip outliers
        for col in X.columns:
            if X[col].std() > 0:
                lower = X[col].quantile(0.01)
                upper = X[col].quantile(0.99)
                X[col] = X[col].clip(lower, upper)
        
        logger.info(f"Features: {X.shape[1]}, Samples: {len(X)}")
        
        # Walk-Forward (MINIMAL)
        train_size = 2000
        test_size = 500
        step_size = 500
        
        num_windows = min(5, (len(X) - train_size - test_size) // step_size)  # MAX 5!
        logger.info(f"Walk-Forward: {num_windows} windows")
        
        all_metrics = []
        output_dir = Path(f'models/ultra_light/{symbol}_{timeframe}')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for i in range(num_windows):
            start_idx = i * step_size
            train_end = start_idx + train_size
            test_end = train_end + test_size
            
            if test_end > len(X):
                break
            
            print(f"\nWindow {i+1}/{num_windows}")
            print("-" * 40)
            
            X_train = X.iloc[start_idx:train_end]
            y_train = y.iloc[start_idx:train_end]
            X_test = X.iloc[train_end:test_end]
            y_test = y.iloc[train_end:test_end]
            
            # Train XGBoost
            print("  Training XGBoost...")
            model = xgb.XGBRegressor(
                n_estimators=100,
                max_depth=4,
                learning_rate=0.05,
                subsample=0.8,
                n_jobs=1,  # SINGLE CORE!
                tree_method='hist',
                random_state=42
            )
            
            model.fit(X_train, y_train, verbose=False)
            y_pred = model.predict(X_test)
            
            # Metrics
            mae = mean_absolute_error(y_test, y_pred)
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            r2 = r2_score(y_test, y_pred)
            dir_acc = 100.0 * ((y_test > 0) == (y_pred > 0)).sum() / len(y_test)
            
            metrics = {
                'window': i + 1,
                'mae': mae,
                'rmse': rmse,
                'r2': r2,
                'directional_accuracy': dir_acc
            }
            all_metrics.append(metrics)
            
            print(f"  MAE: {mae:.2f} pips | R²: {r2:.3f} | Dir: {dir_acc:.1f}%")
            
            # Save
            model_path = output_dir / f'window_{i+1}_xgboost.pkl'
            with open(model_path, 'wb') as f:
                pickle.dump({
                    'model': model,
                    'metrics': metrics,
                    'feature_cols': feature_cols
                }, f)
            
            # Cleanup
            del model
            gc.collect()
        
        # Summary
        print(f"\n{'='*80}")
        print(f"SUMMARY")
        print(f"{'='*80}")
        
        avg_mae = np.mean([m['mae'] for m in all_metrics])
        avg_r2 = np.mean([m['r2'] for m in all_metrics])
        avg_dir = np.mean([m['directional_accuracy'] for m in all_metrics])
        
        print(f"Average MAE: {avg_mae:.2f} pips")
        print(f"Average R²: {avg_r2:.3f}")
        print(f"Average Dir Acc: {avg_dir:.1f}%")
        print(f"\nSaved to: {output_dir}")
        
        # Save summary
        summary = {
            'symbol': symbol,
            'timeframe': timeframe,
            'model': 'XGBoost Only',
            'num_windows': len(all_metrics),
            'avg_mae': float(avg_mae),
            'avg_r2': float(avg_r2),
            'avg_directional_accuracy': float(avg_dir),
            'windows': all_metrics
        }
        
        with open(output_dir / 'summary.json', 'w') as f:
            json.dump(summary, f, indent=2)
        
        return summary


def main():
    print("="*80)
    print("ULTRA-LIGHT TRAINING")
    print("="*80)
    print()
    print("FEATURES:")
    print("  [OK] NUR XGBoost (kein LSTM, kein Ensemble)")
    print("  [OK] Max 5 Windows")
    print("  [OK] Single CPU Core")
    print("  [OK] Minimal Memory")
    print("  [OK] SCHNELLSTES Training (~15-30 Min)")
    print()
    
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'XAUUSD']
    
    for i, s in enumerate(symbols, 1):
        print(f"  {i}. {s}")
    print()
    
    while True:
        choice = input("Symbol (1-7 oder Name): ").strip().upper()
        if choice.isdigit() and 1 <= int(choice) <= 7:
            symbol = symbols[int(choice) - 1]
            break
        elif choice in symbols:
            symbol = choice
            break
        print("[ERROR] Invalid!")
    
    print(f"\n[SELECTED] {symbol}")
    
    if input("\nStart? (Y/n): ").strip().lower() not in ['', 'y', 'yes', 'ja']:
        return
    
    trainer = UltraLightTrainer()
    
    try:
        result = trainer.train_xgboost_only(symbol, '1h')
        print("\n[SUCCESS] DONE!")
    except Exception as e:
        logger.error(f"Failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

