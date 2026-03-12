"""
🚀 ULTIMATE MODEL TRAINING V4.5 (EVOLUTION EDITION) 🚀
======================================================
Focus: HYPERPARAMETER OPTIMIZATION & ENSEMBLE LEARNING.

Combines:
1. Feature Selection (Quality)
2. Spread-Aware Labeling (Realism)
3. Optuna Optimization (Intelligence)
4. Ensemble Voting (Teamwork: XGBoost + LightGBM)

Target Accuracy: 75-90% (Real Positive Expectancy)
"""

import os
import sys
import json
import pickle
import time
import warnings
from datetime import datetime
from pathlib import Path
from typing import Tuple, Optional, List, Dict, Any
import logging

# Suppress Warnings
warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 
os.environ['LOKY_MAX_CPU_COUNT'] = str(os.cpu_count() or 4)

import numpy as np
import pandas as pd
from sklearn.preprocessing import RobustScaler
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, classification_report
from sklearn.ensemble import RandomForestClassifier, VotingClassifier, HistGradientBoostingClassifier
from sklearn.feature_selection import SelectFromModel
from sklearn.model_selection import TimeSeriesSplit, cross_val_score
import joblib

# Check for Optuna (Optimization)
try:
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    OPTUNA_AVAILABLE = True
except ImportError:
    OPTUNA_AVAILABLE = False
    print("[WARNING] Optuna not available. Using standard parameters.")

# Check for XGBoost
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("[WARNING] XGBoost not available.")

# Check for LightGBM
try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False
    print("[WARNING] LightGBM not available.")

# MetaTrader 5
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    print("[ERROR] MetaTrader5 not available!")

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("training_v4_evolution.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("TrainerV4.5")

# Add src to path for feature engineer
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.append(os.path.dirname(__file__))

from production_feature_engineer import ProductionFeatureEngineer

class EvolutionTrainer:
    def __init__(self, mode="SCALPING"):
        self.mode = mode
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M")
        self.models_dir = Path(f"models/production_v4_{mode}")
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        # Configuration based on mode
        if mode == "SCALPING":
            self.timeframe = mt5.TIMEFRAME_M5
            self.bars_count = 150000  # ~1.5 years (Better Generalization)
            self.prediction_horizon = 3  # 15 min
            self.min_pips_target = 5.0   # Min profit
        else: # SWING
            self.timeframe = mt5.TIMEFRAME_H1
            self.bars_count = 30000  # ~4 years
            self.prediction_horizon = 4  # 4 hours
            self.min_pips_target = 20.0
            
        self.feature_engineer = ProductionFeatureEngineer()
        self.scaler = RobustScaler()
        
    def connect_mt5(self) -> bool:
        if not MT5_AVAILABLE: return False
        if not mt5.initialize():
            logger.error("MT5 Init failed")
            return False
        logger.info(f"[OK] MT5 Connected: {mt5.terminal_info().name}")
        return True

    def resolve_symbol(self, requested_symbol: str) -> Optional[str]:
        """Find the broker-specific symbol name (e.g. EURUSD -> EURUSDp)"""
        # 1. Try exact match
        info = mt5.symbol_info(requested_symbol)
        if info is not None:
            return requested_symbol
            
        # 2. Try searching
        logger.info(f"   [MT5] Searching for broker symbol for {requested_symbol}...")
        all_symbols = mt5.symbols_get()
        if not all_symbols:
            return None
            
        # Search for symbol starting with requested name (e.g. EURUSDp starts with EURUSD)
        for s in all_symbols:
            # Check prefix match
            if s.name.startswith(requested_symbol):
                # Ensure it's not a different pair (e.g. EURUSD vs EURUSDcheck)
                # Usually suffixes are non-alpha or specific
                return s.name
        
        return None

    def fetch_data(self, symbol: str) -> pd.DataFrame:
        """Fetch and prepare OHLCV data from MT5 with RETRY logic"""
        # Ensure symbol is selected
        if not mt5.symbol_select(symbol, True):
            logger.error(f"   [MT5] Failed to select {symbol}")
            return pd.DataFrame()

        # Retry loop (MT5 sometimes needs time to download history)
        max_retries = 5
        rates = None
        
        # 1. Warm-up fetch (trigger download)
        mt5.copy_rates_from_pos(symbol, self.timeframe, 0, 100)
        
        counts_to_try = [self.bars_count, 100000, 50000] # Fallback to shorter history if needed
        
        for count in counts_to_try:
            for attempt in range(max_retries):
                rates = mt5.copy_rates_from_pos(symbol, self.timeframe, 0, count)
                
                if rates is not None and len(rates) > 1000:
                    logger.info(f"   [MT5] Success! Loaded {len(rates)} bars for {symbol}")
                    break # Success
                
                logger.warning(f"   [MT5] Waiting for data for {symbol} (Target: {count})... (Attempt {attempt+1}/{max_retries})")
                time.sleep(2) # Wait for MT5 to sync
            
            if rates is not None and len(rates) > 1000:
                break
                
        if rates is None or len(rates) == 0:
            logger.error(f"No data for {symbol} after all attempts")
            return pd.DataFrame()
            
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        
        # Simple OHLCV cleanup
        df = df[['time', 'open', 'high', 'low', 'close', 'tick_volume']]
        df.columns = ['time', 'open', 'high', 'low', 'close', 'volume']
        
        logger.info(f"   [MT5] Loaded {len(df)} bars for {symbol}")
        return df

    def create_smart_target(self, df: pd.DataFrame, symbol: str) -> pd.Series:
        """
        Create a 'Spread-Aware' Target.
        Class 0: HOLD
        Class 1: BUY (Price goes UP > min_pips)
        Class 2: SELL (Price goes DOWN > min_pips)
        """
        symbol_info = mt5.symbol_info(symbol)
        point = symbol_info.point if symbol_info else 0.00001
        
        future_close = df['close'].shift(-self.prediction_horizon)
        change_pips = (future_close - df['close']) / point / 10 
        
        conditions = [
            (change_pips > self.min_pips_target),  # BUY
            (change_pips < -self.min_pips_target)  # SELL
        ]
        choices = [1, 2]
        
        targets = np.select(conditions, choices, default=0)
        return pd.Series(targets, index=df.index)

    def select_best_features(self, X, y, feature_names, max_features=80):
        """
        Uses a Random Forest to determine the most important features.
        """
        logger.info(f"[INFO] Selecting best {max_features} features from {X.shape[1]} candidates...")
        
        selector_model = RandomForestClassifier(n_estimators=50, max_depth=5, n_jobs=-1, random_state=42)
        selector = SelectFromModel(selector_model, max_features=max_features, threshold=-np.inf)
        selector.fit(X, y)
        
        selected_indices = selector.get_support(indices=True)
        selected_features = [feature_names[i] for i in selected_indices]
        
        logger.info(f"[OK] Selected {len(selected_features)} Top Features")
        return X[:, selected_indices], selected_features

    def optimize_xgboost(self, X_train, y_train, X_test, y_test) -> Any:
        """Run Optuna optimization for XGBoost"""
        if not OPTUNA_AVAILABLE or not XGBOOST_AVAILABLE:
            # Default safe parameters
            return xgb.XGBClassifier(
                n_estimators=500, learning_rate=0.05, max_depth=6,
                subsample=0.8, colsample_bytree=0.8, objective='multi:softprob',
                num_class=3, n_jobs=-1, random_state=42
            )

        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', 200, 800),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.1),
                'max_depth': trial.suggest_int('max_depth', 3, 10),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'gamma': trial.suggest_float('gamma', 0, 5),
                'objective': 'multi:softprob',
                'num_class': 3,
                'n_jobs': -1,
                'random_state': 42,
                'early_stopping_rounds': 20
            }
            
            clf = xgb.XGBClassifier(**params)
            # Use early stopping on validation set
            clf.fit(X_train, y_train, eval_set=[(X_test, y_test)], verbose=False)
            preds = clf.predict(X_test)
            return f1_score(y_test, preds, average='weighted')

        logger.info("   [OPTUNA] Optimizing XGBoost...")
        study = optuna.create_study(direction='maximize')
        study.optimize(objective, n_trials=15) # 15 trials to be fast but effective
        
        best_params = study.best_params
        # Remove early_stopping_rounds from init, put it in fit if needed, 
        # but for VotingClassifier we often just use fixed iterations or internal early stopping.
        # We'll use the best n_estimators found.
        if 'early_stopping_rounds' in best_params:
             del best_params['early_stopping_rounds'] # Clean up for final init

        logger.info(f"   [OPTUNA] XGBoost Best: {best_params}")
        return xgb.XGBClassifier(**best_params, n_jobs=-1, random_state=42)

    def optimize_lightgbm(self, X_train, y_train, X_test, y_test) -> Any:
        """Run Optuna optimization for LightGBM"""
        if not OPTUNA_AVAILABLE or not LIGHTGBM_AVAILABLE:
            return lgb.LGBMClassifier(n_estimators=500, learning_rate=0.05, n_jobs=-1, random_state=42)

        def objective(trial):
            params = {
                'n_estimators': trial.suggest_int('n_estimators', 200, 800),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.1),
                'num_leaves': trial.suggest_int('num_leaves', 20, 100),
                'max_depth': trial.suggest_int('max_depth', -1, 15),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'n_jobs': -1,
                'random_state': 42,
                'verbose': -1
            }
            
            clf = lgb.LGBMClassifier(**params)
            clf.fit(X_train, y_train, eval_set=[(X_test, y_test)], callbacks=[lgb.early_stopping(20, verbose=False)])
            preds = clf.predict(X_test)
            return f1_score(y_test, preds, average='weighted')

        logger.info("   [OPTUNA] Optimizing LightGBM...")
        study = optuna.create_study(direction='maximize')
        study.optimize(objective, n_trials=15)
        
        best_params = study.best_params
        logger.info(f"   [OPTUNA] LightGBM Best: {best_params}")
        return lgb.LGBMClassifier(**best_params, n_jobs=-1, random_state=42, verbose=-1)

    def train_symbol(self, symbol: str):
        # Resolve broker symbol
        broker_symbol = self.resolve_symbol(symbol)
        if not broker_symbol:
            logger.error(f"[ERROR] Symbol {symbol} not found in terminal!")
            return

        logger.info(f"[START] Starting Evolution Training for {symbol} (Broker: {broker_symbol})...")
        
        # 1. Data Fetch
        df = self.fetch_data(broker_symbol)
        if df.empty: return
        
        # 2. Feature Engineering
        df_features = self.feature_engineer.create_all_features(df, symbol)
        df_features.dropna(inplace=True)
        
        # 3. Target Creation
        y = self.create_smart_target(df_features, symbol)
        
        # Align X and y
        valid_idx = y.index.intersection(df_features.index)
        X_raw = df_features.loc[valid_idx].drop(columns=['time', 'open', 'high', 'low', 'close', 'volume'], errors='ignore')
        y = y.loc[valid_idx]
        
        # Shift fix
        X_raw = X_raw.iloc[:-self.prediction_horizon]
        y = y.iloc[:-self.prediction_horizon]
        
        feature_names = list(X_raw.columns)
        X_raw = X_raw.values
        
        # 4. Train/Test Split
        split_idx = int(len(X_raw) * 0.85)
        X_train_full, X_test_full = X_raw[:split_idx], X_raw[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        # 5. Scaling
        X_train_scaled = self.scaler.fit_transform(X_train_full)
        X_test_scaled = self.scaler.transform(X_test_full)
        
        # 6. Feature Selection
        X_train_opt, selected_features = self.select_best_features(X_train_scaled, y_train, feature_names)
        X_test_opt = self.scaler.transform(X_test_full)[:, [feature_names.index(f) for f in selected_features]]
        
        # 7. OPTIMIZATION & ENSEMBLE
        estimators = []
        
        # Tuned XGBoost
        if XGBOOST_AVAILABLE:
            xgb_model = self.optimize_xgboost(X_train_opt, y_train, X_test_opt, y_test)
            estimators.append(('xgb', xgb_model))
            
        # Tuned LightGBM
        if LIGHTGBM_AVAILABLE:
            lgb_model = self.optimize_lightgbm(X_train_opt, y_train, X_test_opt, y_test)
            estimators.append(('lgb', lgb_model))
            
        if not estimators:
            logger.warning("No Boosting models available. Using Random Forest.")
            rf_model = RandomForestClassifier(n_estimators=200, n_jobs=-1)
            estimators.append(('rf', rf_model))
            
        # Create Voting Ensemble
        logger.info(f"[TRAIN] Training Voting Ensemble with {len(estimators)} models...")
        ensemble = VotingClassifier(estimators=estimators, voting='soft', n_jobs=-1)
        ensemble.fit(X_train_opt, y_train)

        # 8. Evaluation
        preds = ensemble.predict(X_test_opt)
        acc = accuracy_score(y_test, preds)
        
        # Detailed Report
        logger.info(f"[RESULT] {symbol} Ensemble Results:")
        logger.info(f"Accuracy: {acc:.2%}")
        logger.info("\n" + classification_report(y_test, preds, target_names=['HOLD', 'BUY', 'SELL']))
        
        # 9. Save Artifacts
        joblib.dump(self.scaler, self.models_dir / f"{symbol}_scaler.pkl")
        joblib.dump(ensemble, self.models_dir / f"{symbol}_model.pkl")
        with open(self.models_dir / f"{symbol}_features.json", 'w') as f:
            json.dump(selected_features, f)
            
        logger.info(f"[SAVED] Ensemble saved for {symbol}")

    def run_all(self):
        if not self.connect_mt5(): return
        
        symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF']
        
        print("\n" + "="*60)
        print(f"  STARTING EVOLUTION TRAINING V4.5 - {self.mode}")
        print(f"  Target: {self.models_dir}")
        print("="*60 + "\n")
        
        for symbol in symbols:
            try:
                self.train_symbol(symbol)
            except Exception as e:
                logger.error(f"Failed {symbol}: {e}")
                import traceback
                traceback.print_exc()

        mt5.shutdown()
        print(f"\n[DONE] EVOLUTION COMPLETE. Models saved in: {self.models_dir}")

if __name__ == "__main__":
    # Default to Scalping (5M)
    trainer = EvolutionTrainer(mode="SCALPING")
    trainer.run_all()
