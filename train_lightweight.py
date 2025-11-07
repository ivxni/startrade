"""
LIGHTWEIGHT TRAINING - Für schwächere PCs
==========================================

ÄNDERUNGEN:
- NUR 3 Models statt 5 (XGBoost, RandomForest, LSTM - KEIN GRU, KEIN GB)
- Weniger Walk-Forward Windows (10 statt 17)
- Kleinere LSTM Architektur
- Memory Cleanup nach jedem Window
- Optimierte Batch Sizes
"""

import sys
import os
import gc
import torch
import numpy as np
import pandas as pd
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import pickle
import json

# Import from existing modules
from src.data_collector import DataCollector
from src.data_sources.integrated_data_manager import IntegratedDataManager
from src.advanced_feature_engineer import AdvancedFeatureEngineer

# ML Libraries
import xgboost as xgb
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LightweightTrainer:
    """Lightweight trainer for resource-constrained systems"""
    
    def __init__(self):
        self.data_collector = DataCollector()
        self.integrated_manager = IntegratedDataManager()
        self.feature_engineer = AdvancedFeatureEngineer()
        
        # LIGHTWEIGHT LSTM Config
        self.lstm_config = {
            'hidden_size': 32,      # Reduced from 64
            'num_layers': 1,        # Reduced from 2
            'dropout': 0.1,
            'learning_rate': 0.001,
            'batch_size': 16,       # Reduced from 32
            'epochs': 20,           # Reduced from 50
            'sequence_length': 30
        }
    
    def prepare_data(self, symbol: str, timeframe: str = '1h') -> pd.DataFrame:
        """Load and prepare data with features"""
        logger.info(f"Loading data for {symbol} {timeframe}...")
        
        # Load price data
        df = self.data_collector.load_data(symbol, timeframe=timeframe)
        if df is None or df.empty:
            raise ValueError(f"No data for {symbol}")
        
        logger.info(f"Loaded {len(df)} bars")
        
        # Add integrated features (macro + sentiment)
        logger.info("Adding macro and sentiment features...")
        df = self.integrated_manager.get_enriched_market_data(symbol, df)
        
        # Add technical features
        logger.info("Adding technical features...")
        df = self.feature_engineer.add_all_features(df)
        
        # Create target
        df = self._create_target(df)
        
        # Drop NaN
        initial_len = len(df)
        df = df.dropna()
        logger.info(f"Dropped {initial_len - len(df)} rows with NaN")
        
        logger.info(f"Final dataset: {len(df)} rows, {len(df.columns)} features")
        
        return df
    
    def _create_target(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create target: future pip movement"""
        df = df.copy()
        
        # Future pips (2 bars ahead for 1h)
        df['target'] = (df['close'].shift(-2) - df['close']) * 10000
        
        return df
    
    def train_lightweight_model(self, symbol: str, timeframe: str = '1h'):
        """Train with reduced resource usage"""
        
        print("="*80)
        print(f"🚀 LIGHTWEIGHT TRAINING: {symbol} {timeframe}")
        print("="*80)
        print()
        
        # Prepare data
        df = self.prepare_data(symbol, timeframe)
        
        # Remove string columns
        string_cols = df.select_dtypes(include=['object']).columns.tolist()
        if string_cols:
            logger.info(f"Removing string columns: {string_cols}")
            df = df.drop(columns=string_cols)
        
        # Features and target
        feature_cols = [col for col in df.columns if col not in ['target', 'time']]
        X = df[feature_cols]
        y = df['target']
        
        # Data cleaning
        X = X.replace([np.inf, -np.inf], np.nan)
        X = X.ffill().fillna(0)
        
        # Clip outliers
        for col in X.columns:
            if X[col].std() > 0:
                lower = X[col].quantile(0.01)
                upper = X[col].quantile(0.99)
                X[col] = X[col].clip(lower, upper)
        
        logger.info(f"Features: {X.shape[1]}")
        logger.info(f"Samples: {len(X)}")
        
        # Walk-Forward with REDUCED WINDOWS
        train_size = 2000  # bars
        test_size = 500    # bars
        step_size = 500    # bars
        
        max_start = len(X) - train_size - test_size
        num_windows = min(10, max(1, max_start // step_size))  # MAX 10 WINDOWS
        
        logger.info(f"Walk-Forward: {num_windows} windows")
        
        all_metrics = []
        
        # Create output directory
        output_dir = Path(f'models/lightweight/{symbol}_{timeframe}')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        for i in range(num_windows):
            start_idx = i * step_size
            train_end = start_idx + train_size
            test_end = train_end + test_size
            
            if test_end > len(X):
                break
            
            print(f"\n{'='*80}")
            print(f"Window {i+1}/{num_windows}")
            print(f"{'='*80}")
            
            X_train = X.iloc[start_idx:train_end]
            y_train = y.iloc[start_idx:train_end]
            X_test = X.iloc[train_end:test_end]
            y_test = y.iloc[train_end:test_end]
            
            # Train only 3 models
            models = {}
            predictions = {}
            
            # 1. XGBoost (Fast & Good)
            print(f"  [1/3] Training XGBoost...")
            xgb_model = xgb.XGBRegressor(
                n_estimators=100,      # Reduced from 200
                max_depth=4,           # Reduced from 6
                learning_rate=0.05,
                subsample=0.8,
                n_jobs=2,              # Limit CPU cores
                tree_method='hist',
                random_state=42
            )
            xgb_model.fit(X_train, y_train, verbose=False)
            predictions['xgb'] = xgb_model.predict(X_test)
            models['xgb'] = xgb_model
            
            # Memory cleanup
            gc.collect()
            
            # 2. Random Forest (Stable)
            print(f"  [2/3] Training RandomForest...")
            rf_model = RandomForestRegressor(
                n_estimators=50,       # Reduced from 100
                max_depth=10,          # Reduced from 15
                min_samples_split=10,
                n_jobs=2,              # Limit CPU cores
                random_state=42
            )
            rf_model.fit(X_train, y_train)
            predictions['rf'] = rf_model.predict(X_test)
            models['rf'] = rf_model
            
            # Memory cleanup
            gc.collect()
            
            # 3. LIGHTWEIGHT LSTM
            print(f"  [3/3] Training Lightweight LSTM...")
            try:
                lstm_pred = self._train_lightweight_lstm(
                    X_train, y_train, X_test
                )
                predictions['lstm'] = lstm_pred
            except Exception as e:
                logger.warning(f"LSTM failed: {e}. Using fallback.")
                predictions['lstm'] = predictions['xgb']  # Fallback to XGBoost
            
            # Force memory cleanup
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            gc.collect()
            
            # Ensemble prediction (simple average)
            y_pred = np.mean([pred for pred in predictions.values()], axis=0)
            
            # Metrics
            mae = mean_absolute_error(y_test, y_pred)
            rmse = np.sqrt(mean_squared_error(y_test, y_pred))
            r2 = r2_score(y_test, y_pred)
            
            # Directional accuracy
            direction_correct = ((y_test > 0) == (y_pred > 0)).sum()
            dir_acc = 100.0 * direction_correct / len(y_test)
            
            metrics = {
                'window': i + 1,
                'mae': mae,
                'rmse': rmse,
                'r2': r2,
                'directional_accuracy': dir_acc,
                'models': list(predictions.keys())
            }
            all_metrics.append(metrics)
            
            print(f"\n  Results:")
            print(f"    MAE: {mae:.2f} pips")
            print(f"    RMSE: {rmse:.2f} pips")
            print(f"    R²: {r2:.3f}")
            print(f"    Dir Acc: {dir_acc:.1f}%")
            
            # Save ensemble for this window
            ensemble_path = output_dir / f'window_{i+1}_ensemble.pkl'
            with open(ensemble_path, 'wb') as f:
                pickle.dump({
                    'models': models,
                    'metrics': metrics,
                    'feature_cols': feature_cols
                }, f)
            
            logger.info(f"Saved: {ensemble_path}")
        
        # Summary
        print(f"\n{'='*80}")
        print(f"SUMMARY: {symbol} {timeframe}")
        print(f"{'='*80}")
        
        avg_mae = np.mean([m['mae'] for m in all_metrics])
        avg_rmse = np.mean([m['rmse'] for m in all_metrics])
        avg_r2 = np.mean([m['r2'] for m in all_metrics])
        avg_dir = np.mean([m['directional_accuracy'] for m in all_metrics])
        
        print(f"Average Metrics:")
        print(f"  MAE: {avg_mae:.2f} pips")
        print(f"  RMSE: {avg_rmse:.2f} pips")
        print(f"  R²: {avg_r2:.3f}")
        print(f"  Directional Accuracy: {avg_dir:.1f}%")
        print(f"\nModels saved to: {output_dir}")
        
        # Save summary
        summary = {
            'symbol': symbol,
            'timeframe': timeframe,
            'num_windows': len(all_metrics),
            'avg_mae': float(avg_mae),
            'avg_rmse': float(avg_rmse),
            'avg_r2': float(avg_r2),
            'avg_directional_accuracy': float(avg_dir),
            'windows': all_metrics
        }
        
        summary_path = output_dir / 'training_summary.json'
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        return summary
    
    def _train_lightweight_lstm(self, X_train, y_train, X_test):
        """Train a very lightweight LSTM"""
        import torch
        import torch.nn as nn
        from torch.utils.data import TensorDataset, DataLoader
        
        # Prepare sequences
        seq_len = self.lstm_config['sequence_length']
        
        def create_sequences(X, y):
            X_seq, y_seq = [], []
            for i in range(len(X) - seq_len):
                X_seq.append(X[i:i+seq_len])
                y_seq.append(y[i+seq_len])
            return np.array(X_seq), np.array(y_seq)
        
        X_train_seq, y_train_seq = create_sequences(X_train.values, y_train.values)
        X_test_seq, y_test_seq = create_sequences(X_test.values, y_test.values)
        
        # Convert to tensors
        X_train_t = torch.FloatTensor(X_train_seq)
        y_train_t = torch.FloatTensor(y_train_seq)
        X_test_t = torch.FloatTensor(X_test_seq)
        
        # Simple LSTM
        class SimpleLSTM(nn.Module):
            def __init__(self, input_size, hidden_size):
                super().__init__()
                self.lstm = nn.LSTM(input_size, hidden_size, batch_first=True)
                self.fc = nn.Linear(hidden_size, 1)
            
            def forward(self, x):
                _, (h, _) = self.lstm(x)
                return self.fc(h[-1]).squeeze()
        
        model = SimpleLSTM(
            X_train_seq.shape[2],
            self.lstm_config['hidden_size']
        )
        
        criterion = nn.MSELoss()
        optimizer = torch.optim.Adam(model.parameters(), lr=self.lstm_config['learning_rate'])
        
        # Train
        dataset = TensorDataset(X_train_t, y_train_t)
        loader = DataLoader(dataset, batch_size=self.lstm_config['batch_size'], shuffle=True)
        
        model.train()
        for epoch in range(self.lstm_config['epochs']):
            for batch_X, batch_y in loader:
                optimizer.zero_grad()
                pred = model(batch_X)
                loss = criterion(pred, batch_y)
                loss.backward()
                optimizer.step()
        
        # Predict
        model.eval()
        with torch.no_grad():
            predictions = model(X_test_t).numpy()
        
        return predictions


def main():
    """Interactive main function"""
    
    print("="*80)
    print("🪶 LIGHTWEIGHT TRAINING - Für schwächere PCs")
    print("="*80)
    print()
    print("OPTIMIERUNGEN:")
    print("  ✅ Nur 3 Models (XGBoost, RandomForest, Mini-LSTM)")
    print("  ✅ Max 10 Walk-Forward Windows")
    print("  ✅ Kleinere LSTM Architektur")
    print("  ✅ Memory Cleanup nach jedem Window")
    print("  ✅ Begrenzte CPU Cores")
    print()
    
    # Available symbols
    available_symbols = [
        'EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD',
        'USDCAD', 'NZDUSD', 'XAUUSD'
    ]
    
    print("Available Symbols:")
    for i, symbol in enumerate(available_symbols, 1):
        print(f"  {i}. {symbol}")
    print()
    
    # Get user input
    while True:
        choice = input("Enter symbol number (1-7) or name: ").strip().upper()
        
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(available_symbols):
                symbol = available_symbols[idx]
                break
        elif choice in available_symbols:
            symbol = choice
            break
        else:
            print("❌ Invalid input!")
    
    print(f"\n✅ Selected: {symbol}")
    print()
    
    confirm = input("Start training? (Y/n): ").strip().lower()
    if confirm and confirm not in ['y', 'yes', 'ja']:
        print("❌ Cancelled.")
        return
    
    print()
    
    # Train
    trainer = LightweightTrainer()
    
    try:
        result = trainer.train_lightweight_model(symbol, '1h')
        
        print()
        print("="*80)
        print("✅ TRAINING COMPLETE!")
        print("="*80)
        
    except Exception as e:
        logger.error(f"Training failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()

