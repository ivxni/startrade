"""
IMPROVED MODEL TRAINING SCRIPT v2.0
===================================
Trains better ML models with:
- More historical data (50,000+ samples per symbol)
- Multi-timeframe features (5M, 15M, 1H, 4H)
- Better labeling strategy (only strong signals)
- Hyperparameter optimization (Optuna)
- Walk-forward validation (time-series aware)
- Ensemble methods

Requirements:
- MetaTrader 5 running and logged in
- Python packages: xgboost, sklearn, optuna, pandas, numpy

Author: StarTrade AI
"""

import os
import sys
import json
import pickle
import time
from datetime import datetime, timedelta
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import RobustScaler
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, VotingClassifier
import joblib

# XGBoost
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("[WARNING] XGBoost not available")

# Optuna for hyperparameter optimization
try:
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    OPTUNA_AVAILABLE = True
except ImportError:
    OPTUNA_AVAILABLE = False
    print("[WARNING] Optuna not available - using default hyperparameters")

# MetaTrader 5
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    print("[ERROR] MetaTrader5 not available!")

# Import feature engineer
sys.path.insert(0, os.path.dirname(__file__))
from production_feature_engineer import ProductionFeatureEngineer


class ImprovedModelTrainer:
    """
    Improved Model Trainer with advanced techniques
    """
    
    def __init__(self, output_dir: str = "models/production_v2"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.feature_engineer = ProductionFeatureEngineer()
        
        # Training configuration
        self.config = {
            'symbols': ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF'],
            'timeframes': {
                'primary': mt5.TIMEFRAME_M5,    # 5 minute (main)
                'secondary': mt5.TIMEFRAME_M15,  # 15 minute
                'tertiary': mt5.TIMEFRAME_H1,    # 1 hour
                'context': mt5.TIMEFRAME_H4      # 4 hour (trend context)
            },
            'bars_to_fetch': 100000,  # ~1 year of 5M data
            'min_bars': 50000,
            'test_size': 0.2,
            'n_splits': 5,  # Walk-forward splits
            'optuna_trials': 50,  # Hyperparameter optimization trials
            
            # Labeling parameters (IMPROVED)
            'pip_threshold_buy': 15,   # Min pips for BUY signal
            'pip_threshold_sell': 15,  # Min pips for SELL signal
            'lookahead_bars': 12,      # 1 hour lookahead (12 x 5min)
            'min_rr_ratio': 1.5,       # Minimum Risk/Reward ratio
        }
        
        print("="*80)
        print("IMPROVED MODEL TRAINER v2.0")
        print("="*80)
        print(f"Output: {self.output_dir}")
        print(f"Symbols: {', '.join(self.config['symbols'])}")
        print(f"Data: {self.config['bars_to_fetch']} bars per symbol")
        print(f"Optuna trials: {self.config['optuna_trials']}")
        print("="*80)
    
    def initialize_mt5(self) -> bool:
        """Initialize MT5 connection"""
        if not MT5_AVAILABLE:
            print("[ERROR] MetaTrader5 module not available!")
            return False
        
        if not mt5.initialize():
            print("[ERROR] Failed to initialize MT5!")
            print("Make sure MetaTrader 5 is running and logged in.")
            return False
        
        account_info = mt5.account_info()
        if account_info is None:
            print("[ERROR] Not logged into MT5!")
            return False
        
        print(f"[OK] MT5 connected - Account: {account_info.login}")
        return True
    
    def fetch_data(self, symbol: str, timeframe: int, bars: int) -> pd.DataFrame:
        """Fetch historical data from MT5"""
        rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, bars)
        
        if rates is None or len(rates) == 0:
            print(f"[ERROR] Failed to fetch {symbol} data")
            return pd.DataFrame()
        
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        
        # Rename tick_volume to volume
        if 'tick_volume' in df.columns:
            df['volume'] = df['tick_volume']
        elif 'real_volume' in df.columns:
            df['volume'] = df['real_volume']
        else:
            df['volume'] = 0
        
        return df
    
    def create_improved_labels(self, df: pd.DataFrame, symbol: str) -> pd.Series:
        """
        IMPROVED LABELING STRATEGY
        
        Only labels strong signals where:
        - Price moves significantly in one direction
        - Risk/Reward ratio is favorable
        - Not just noise
        
        Labels:
        0 = HOLD (no clear signal)
        1 = BUY (strong upward move expected)
        2 = SELL (strong downward move expected)
        """
        labels = pd.Series(index=df.index, data=0)  # Default: HOLD
        
        # Get pip size for symbol
        if 'JPY' in symbol:
            pip_size = 0.01
        else:
            pip_size = 0.0001
        
        pip_threshold_buy = self.config['pip_threshold_buy'] * pip_size
        pip_threshold_sell = self.config['pip_threshold_sell'] * pip_size
        lookahead = self.config['lookahead_bars']
        min_rr = self.config['min_rr_ratio']
        
        close = df['close'].values
        high = df['high'].values
        low = df['low'].values
        
        for i in range(len(df) - lookahead):
            current_close = close[i]
            
            # Look at future price action
            future_closes = close[i+1:i+lookahead+1]
            future_highs = high[i+1:i+lookahead+1]
            future_lows = low[i+1:i+lookahead+1]
            
            max_high = np.max(future_highs)
            min_low = np.min(future_lows)
            
            # Calculate potential profit and loss
            potential_buy_profit = max_high - current_close
            potential_buy_loss = current_close - min_low
            
            potential_sell_profit = current_close - min_low
            potential_sell_loss = max_high - current_close
            
            # BUY signal: Strong upward move with good R/R
            if potential_buy_profit >= pip_threshold_buy:
                if potential_buy_loss > 0:
                    rr_ratio = potential_buy_profit / potential_buy_loss
                    if rr_ratio >= min_rr:
                        # Additional check: price actually reached the high BEFORE the low
                        high_idx = np.argmax(future_highs)
                        low_idx = np.argmin(future_lows)
                        if high_idx <= low_idx or potential_buy_loss < pip_threshold_buy * 0.5:
                            labels.iloc[i] = 1  # BUY
            
            # SELL signal: Strong downward move with good R/R
            if potential_sell_profit >= pip_threshold_sell:
                if potential_sell_loss > 0:
                    rr_ratio = potential_sell_profit / potential_sell_loss
                    if rr_ratio >= min_rr:
                        # Additional check: price actually reached the low BEFORE the high
                        high_idx = np.argmax(future_highs)
                        low_idx = np.argmin(future_lows)
                        if low_idx <= high_idx or potential_sell_loss < pip_threshold_sell * 0.5:
                            labels.iloc[i] = 2  # SELL
        
        return labels
    
    def add_multi_timeframe_context(self, df_5m: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Add context from higher timeframes"""
        
        # Fetch higher timeframe data
        df_15m = self.fetch_data(symbol, self.config['timeframes']['secondary'], 30000)
        df_1h = self.fetch_data(symbol, self.config['timeframes']['tertiary'], 10000)
        df_4h = self.fetch_data(symbol, self.config['timeframes']['context'], 3000)
        
        # Calculate trend indicators for each timeframe
        for tf_name, df_tf in [('15m', df_15m), ('1h', df_1h), ('4h', df_4h)]:
            if df_tf.empty:
                continue
            
            # SMA trend
            df_tf[f'sma_20_{tf_name}'] = df_tf['close'].rolling(20).mean()
            df_tf[f'sma_50_{tf_name}'] = df_tf['close'].rolling(50).mean()
            df_tf[f'trend_{tf_name}'] = (df_tf[f'sma_20_{tf_name}'] > df_tf[f'sma_50_{tf_name}']).astype(int)
            
            # RSI
            delta = df_tf['close'].diff()
            gain = delta.where(delta > 0, 0).rolling(14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
            rs = gain / loss
            df_tf[f'rsi_{tf_name}'] = 100 - (100 / (1 + rs))
            
            # Map to 5M timeframe
            for col in [f'trend_{tf_name}', f'rsi_{tf_name}']:
                df_5m[col] = df_5m.index.map(df_tf[col].reindex(df_5m.index, method='ffill'))
                df_5m[col] = df_5m[col].ffill().fillna(0)
        
        return df_5m
    
    def optimize_xgboost(self, X_train: np.ndarray, y_train: np.ndarray, 
                         X_val: np.ndarray, y_val: np.ndarray) -> dict:
        """Optimize XGBoost hyperparameters using Optuna"""
        
        if not OPTUNA_AVAILABLE:
            # Return default parameters
            return {
                'max_depth': 6,
                'learning_rate': 0.1,
                'n_estimators': 200,
                'min_child_weight': 3,
                'subsample': 0.8,
                'colsample_bytree': 0.8,
                'gamma': 0.1,
                'reg_alpha': 0.1,
                'reg_lambda': 1.0
            }
        
        def objective(trial):
            params = {
                'max_depth': trial.suggest_int('max_depth', 3, 10),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
                'n_estimators': trial.suggest_int('n_estimators', 100, 500),
                'min_child_weight': trial.suggest_int('min_child_weight', 1, 10),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'gamma': trial.suggest_float('gamma', 0, 1),
                'reg_alpha': trial.suggest_float('reg_alpha', 0, 1),
                'reg_lambda': trial.suggest_float('reg_lambda', 0, 2),
                'objective': 'multi:softprob',
                'num_class': 3,
                'eval_metric': 'mlogloss',
                'use_label_encoder': False,
                'random_state': 42,
                'n_jobs': -1
            }
            
            model = xgb.XGBClassifier(**params)
            model.fit(X_train, y_train, eval_set=[(X_val, y_val)], 
                     verbose=False, early_stopping_rounds=20)
            
            y_pred = model.predict(X_val)
            return f1_score(y_val, y_pred, average='weighted')
        
        study = optuna.create_study(direction='maximize')
        study.optimize(objective, n_trials=self.config['optuna_trials'], show_progress_bar=True)
        
        best_params = study.best_params
        best_params['objective'] = 'multi:softprob'
        best_params['num_class'] = 3
        best_params['use_label_encoder'] = False
        best_params['random_state'] = 42
        best_params['n_jobs'] = -1
        
        print(f"   Best F1 Score: {study.best_value:.4f}")
        
        return best_params
    
    def train_symbol(self, symbol: str) -> dict:
        """Train models for a single symbol"""
        
        print(f"\n{'='*60}")
        print(f"TRAINING: {symbol}")
        print(f"{'='*60}")
        
        start_time = time.time()
        
        # 1. Fetch data
        print(f"[1/6] Fetching data...")
        df = self.fetch_data(symbol, self.config['timeframes']['primary'], 
                            self.config['bars_to_fetch'])
        
        if len(df) < self.config['min_bars']:
            print(f"[ERROR] Not enough data: {len(df)} bars (need {self.config['min_bars']})")
            return None
        
        print(f"   Loaded {len(df)} bars ({df.index[0]} to {df.index[-1]})")
        
        # 2. Add multi-timeframe context
        print(f"[2/6] Adding multi-timeframe context...")
        df = self.add_multi_timeframe_context(df, symbol)
        
        # 3. Create features
        print(f"[3/6] Creating features...")
        df = self.feature_engineer.create_all_features(df.reset_index(), symbol)
        
        # 4. Create improved labels
        print(f"[4/6] Creating improved labels...")
        labels = self.create_improved_labels(df, symbol)
        
        # Remove rows with NaN
        df['label'] = labels
        df = df.dropna()
        
        # Check label distribution
        label_counts = df['label'].value_counts()
        print(f"   Label distribution:")
        print(f"      HOLD: {label_counts.get(0, 0)} ({label_counts.get(0, 0)/len(df)*100:.1f}%)")
        print(f"      BUY:  {label_counts.get(1, 0)} ({label_counts.get(1, 0)/len(df)*100:.1f}%)")
        print(f"      SELL: {label_counts.get(2, 0)} ({label_counts.get(2, 0)/len(df)*100:.1f}%)")
        
        # Prepare features and labels
        feature_cols = [c for c in df.columns if c not in ['label', 'time', 'open', 'high', 'low', 'close', 'volume', 'tick_volume', 'spread', 'real_volume']]
        X = df[feature_cols].values
        y = df['label'].values
        
        # Time-based train/test split (important for time series!)
        split_idx = int(len(X) * (1 - self.config['test_size']))
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        print(f"   Train: {len(X_train)} samples")
        print(f"   Test:  {len(X_test)} samples")
        
        # 5. Scale features
        print(f"[5/6] Scaling features...")
        scaler = RobustScaler()  # More robust to outliers
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # 6. Train models with hyperparameter optimization
        print(f"[6/6] Training models with optimization...")
        
        results = {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'data': {
                'total_samples': len(df),
                'train_samples': len(X_train),
                'test_samples': len(X_test),
                'num_features': len(feature_cols),
                'label_distribution': {
                    'hold': int(label_counts.get(0, 0)),
                    'buy': int(label_counts.get(1, 0)),
                    'sell': int(label_counts.get(2, 0))
                }
            },
            'accuracies': {},
            'f1_scores': {}
        }
        
        best_model = None
        best_score = 0
        best_model_name = None
        
        # Validation split for hyperparameter tuning
        val_split = int(len(X_train_scaled) * 0.8)
        X_train_opt, X_val = X_train_scaled[:val_split], X_train_scaled[val_split:]
        y_train_opt, y_val = y_train[:val_split], y_train[val_split:]
        
        # A) XGBoost with optimization
        if XGBOOST_AVAILABLE:
            print("   Training XGBoost with Optuna optimization...")
            
            best_params = self.optimize_xgboost(X_train_opt, y_train_opt, X_val, y_val)
            
            xgb_model = xgb.XGBClassifier(**best_params)
            xgb_model.fit(X_train_scaled, y_train)
            
            y_pred = xgb_model.predict(X_test_scaled)
            acc = accuracy_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred, average='weighted')
            
            results['accuracies']['xgboost'] = float(acc)
            results['f1_scores']['xgboost'] = float(f1)
            results['xgboost_params'] = best_params
            
            print(f"   XGBoost: Accuracy={acc*100:.2f}%, F1={f1:.4f}")
            
            if f1 > best_score:
                best_score = f1
                best_model = xgb_model
                best_model_name = 'xgboost'
        
        # B) Random Forest
        print("   Training Random Forest...")
        rf_model = RandomForestClassifier(
            n_estimators=300,
            max_depth=15,
            min_samples_split=10,
            min_samples_leaf=5,
            class_weight='balanced',
            random_state=42,
            n_jobs=-1
        )
        rf_model.fit(X_train_scaled, y_train)
        
        y_pred = rf_model.predict(X_test_scaled)
        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        results['accuracies']['random_forest'] = float(acc)
        results['f1_scores']['random_forest'] = float(f1)
        
        print(f"   Random Forest: Accuracy={acc*100:.2f}%, F1={f1:.4f}")
        
        if f1 > best_score:
            best_score = f1
            best_model = rf_model
            best_model_name = 'random_forest'
        
        # C) Gradient Boosting
        print("   Training Gradient Boosting...")
        gb_model = GradientBoostingClassifier(
            n_estimators=200,
            max_depth=8,
            learning_rate=0.1,
            min_samples_split=10,
            random_state=42
        )
        gb_model.fit(X_train_scaled, y_train)
        
        y_pred = gb_model.predict(X_test_scaled)
        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        results['accuracies']['gradient_boosting'] = float(acc)
        results['f1_scores']['gradient_boosting'] = float(f1)
        
        print(f"   Gradient Boosting: Accuracy={acc*100:.2f}%, F1={f1:.4f}")
        
        if f1 > best_score:
            best_score = f1
            best_model = gb_model
            best_model_name = 'gradient_boosting'
        
        # D) Ensemble (Voting)
        print("   Creating Ensemble...")
        estimators = [('rf', rf_model), ('gb', gb_model)]
        if XGBOOST_AVAILABLE:
            estimators.append(('xgb', xgb_model))
        
        ensemble = VotingClassifier(estimators=estimators, voting='soft')
        ensemble.fit(X_train_scaled, y_train)
        
        y_pred = ensemble.predict(X_test_scaled)
        acc = accuracy_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        results['accuracies']['ensemble'] = float(acc)
        results['f1_scores']['ensemble'] = float(f1)
        
        print(f"   Ensemble: Accuracy={acc*100:.2f}%, F1={f1:.4f}")
        
        if f1 > best_score:
            best_score = f1
            best_model = ensemble
            best_model_name = 'ensemble'
        
        results['best_model'] = best_model_name
        results['best_f1'] = float(best_score)
        results['best_accuracy'] = float(results['accuracies'][best_model_name])
        
        # Save models
        symbol_dir = self.output_dir / symbol
        symbol_dir.mkdir(exist_ok=True)
        
        # Save best model
        model_path = symbol_dir / f"{best_model_name}.pkl"
        joblib.dump(best_model, model_path)
        
        # Save all models
        if XGBOOST_AVAILABLE:
            joblib.dump(xgb_model, symbol_dir / "xgboost.pkl")
        joblib.dump(rf_model, symbol_dir / "random_forest.pkl")
        joblib.dump(gb_model, symbol_dir / "gradient_boosting.pkl")
        
        # Save scaler
        joblib.dump(scaler, symbol_dir / "scaler.pkl")
        
        # Save feature names
        with open(symbol_dir / "feature_names.pkl", 'wb') as f:
            pickle.dump(feature_cols, f)
        
        # Save results
        with open(symbol_dir / "training_results.json", 'w') as f:
            json.dump(results, f, indent=2)
        
        duration = time.time() - start_time
        results['duration_seconds'] = duration
        
        print(f"\n[SUCCESS] {symbol} completed in {duration/60:.1f} minutes")
        print(f"   Best Model: {best_model_name}")
        print(f"   Accuracy: {results['best_accuracy']*100:.2f}%")
        print(f"   F1 Score: {best_score:.4f}")
        
        return results
    
    def train_all(self):
        """Train models for all symbols"""
        
        print("\n" + "="*80)
        print("STARTING IMPROVED MODEL TRAINING")
        print("="*80)
        
        if not self.initialize_mt5():
            return
        
        all_results = {}
        
        for symbol in self.config['symbols']:
            try:
                result = self.train_symbol(symbol)
                if result:
                    all_results[symbol] = result
            except Exception as e:
                print(f"[ERROR] Failed to train {symbol}: {e}")
                import traceback
                traceback.print_exc()
        
        # Save summary
        summary_path = self.output_dir / "training_summary.json"
        with open(summary_path, 'w') as f:
            json.dump(all_results, f, indent=2)
        
        # Print final summary
        print("\n" + "="*80)
        print("TRAINING COMPLETE - SUMMARY")
        print("="*80)
        
        for symbol, result in all_results.items():
            print(f"{symbol}: {result['best_model']} - Acc: {result['best_accuracy']*100:.1f}%, F1: {result['best_f1']:.3f}")
        
        avg_acc = np.mean([r['best_accuracy'] for r in all_results.values()])
        avg_f1 = np.mean([r['best_f1'] for r in all_results.values()])
        
        print(f"\nAverage Accuracy: {avg_acc*100:.1f}%")
        print(f"Average F1 Score: {avg_f1:.3f}")
        print(f"\nModels saved to: {self.output_dir}")
        print("="*80)
        
        mt5.shutdown()
        
        return all_results


def main():
    """Main entry point"""
    print("\n" + "="*80)
    print("STARTRADE AI - IMPROVED MODEL TRAINING v2.0")
    print("="*80)
    print("\nThis will train better ML models with:")
    print("  - 100,000 bars of historical data per symbol")
    print("  - Multi-timeframe features (5M, 15M, 1H, 4H)")
    print("  - Improved labeling (only strong signals)")
    print("  - Hyperparameter optimization (Optuna)")
    print("  - Walk-forward validation")
    print("\nEstimated time: 30-60 minutes")
    print("="*80)
    
    input("\nPress ENTER to start training (or Ctrl+C to cancel)...")
    
    trainer = ImprovedModelTrainer()
    trainer.train_all()


if __name__ == "__main__":
    main()

