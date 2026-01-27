"""
🚀 RECOVERY TRAINING V5 (EMERGENCY FIX) 🚀
==========================================
Focus: FIXING USDJPY & ENSURING DATA QUALITY
"""

import os
import sys
import json
import time
import warnings
from datetime import datetime
from pathlib import Path
import logging
import numpy as np
import pandas as pd
from sklearn.preprocessing import RobustScaler
from sklearn.metrics import accuracy_score, f1_score, classification_report
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.feature_selection import SelectFromModel
import joblib

# Suppress Warnings
warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 

# Check for XGBoost/LightGBM
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False

try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False

try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("training_recovery_v5.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("TrainerV5")

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.append(os.path.dirname(__file__))

from production_feature_engineer import ProductionFeatureEngineer

class RecoveryTrainer:
    def __init__(self):
        self.models_dir = Path("models/production") # SAVE DIRECTLY TO PRODUCTION
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
        self.timeframe = mt5.TIMEFRAME_M5
        self.bars_count = 100000  # 100k bars is enough for recovery
        self.prediction_horizon = 3 
        self.min_pips_target = 5.0
        
        self.feature_engineer = ProductionFeatureEngineer()
        self.scaler = RobustScaler()
        self.summary = {}

    def connect_mt5(self) -> bool:
        if not MT5_AVAILABLE: return False
        if not mt5.initialize():
            logger.error("MT5 Init failed")
            return False
        return True

    def resolve_symbol(self, requested_symbol: str) -> str:
        info = mt5.symbol_info(requested_symbol)
        if info: return requested_symbol
        
        all_symbols = mt5.symbols_get()
        for s in all_symbols:
            if s.name.startswith(requested_symbol):
                return s.name
        return requested_symbol

    def fetch_data(self, symbol: str) -> pd.DataFrame:
        # Ensure symbol is selected in Market Watch
        if not mt5.symbol_select(symbol, True):
            logger.error(f"Failed to select symbol {symbol} in MT5")
            return pd.DataFrame()

        # Retry loop with different bar counts (fallback strategy)
        # 100k might be too much if history is not fully synced
        counts_to_try = [100000, 50000, 10000, 5000]
        rates = None
        
        for count in counts_to_try:
            logger.info(f"   Trying to fetch {count} bars for {symbol}...")
            
            for attempt in range(3): # 3 attempts per count
                try:
                    rates = mt5.copy_rates_from_pos(symbol, self.timeframe, 0, count)
                    
                    if rates is not None and len(rates) > 0:
                        logger.info(f"   [OK] Loaded {len(rates)} bars")
                        break # Success
                        
                    error_code = mt5.last_error()
                    if error_code[0] == -2: # Invalid params - usually means count is too high for available history
                        logger.warning(f"   Invalid params for {count} bars (History not ready?)")
                        break # Break inner loop to try lower count immediately
                        
                    logger.warning(f"   Waiting... (Attempt {attempt+1}/3) [Error: {error_code}]")
                    time.sleep(1) 
                    
                except Exception as e:
                    logger.error(f"   Exception during fetch: {e}")
            
            if rates is not None and len(rates) > 0:
                break # Found data, stop trying lower counts

        if rates is None or len(rates) == 0:
            logger.error(f"Failed to fetch data for {symbol} after all attempts.")
            return pd.DataFrame()
            
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df = df[['time', 'open', 'high', 'low', 'close', 'tick_volume']]
        df.columns = ['time', 'open', 'high', 'low', 'close', 'volume']
        return df

    def create_smart_target(self, df: pd.DataFrame, symbol: str) -> pd.Series:
        symbol_info = mt5.symbol_info(symbol)
        point = symbol_info.point if symbol_info else 0.00001
        
        # JPY FIX: Increase target for JPY pairs to reduce noise
        target_pips = self.min_pips_target
        if 'JPY' in symbol:
            target_pips = 8.0 # Higher threshold for JPY
            
        future_close = df['close'].shift(-self.prediction_horizon)
        change_pips = (future_close - df['close']) / point / 10 
        
        conditions = [
            (change_pips > target_pips),  # BUY
            (change_pips < -target_pips)  # SELL
        ]
        choices = [1, 2]
        targets = np.select(conditions, choices, default=0)
        return pd.Series(targets, index=df.index)

    def train_symbol(self, symbol: str):
        broker_symbol = self.resolve_symbol(symbol)
        logger.info(f"Training {symbol} (Broker: {broker_symbol})...")
        
        df = self.fetch_data(broker_symbol)
        if df.empty: return
        
        df_features = self.feature_engineer.create_all_features(df, symbol)
        df_features.dropna(inplace=True)
        
        y = self.create_smart_target(df_features, broker_symbol)
        
        valid_idx = y.index.intersection(df_features.index)
        X = df_features.loc[valid_idx].drop(columns=['time', 'open', 'high', 'low', 'close', 'volume'], errors='ignore')
        y = y.loc[valid_idx]
        
        # Shift fix
        X = X.iloc[:-self.prediction_horizon]
        y = y.iloc[:-self.prediction_horizon]
        
        feature_names = list(X.columns)
        X_vals = X.values
        
        # Split
        split = int(len(X_vals) * 0.90) # Use more data for training
        X_train, X_test = X_vals[:split], X_vals[split:]
        y_train, y_test = y[:split], y[split:]
        
        # Scale
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Feature Selection
        selector = SelectFromModel(RandomForestClassifier(n_estimators=50, max_depth=5, n_jobs=-1), max_features=60)
        selector.fit(X_train_scaled, y_train)
        selected_indices = selector.get_support(indices=True)
        selected_features = [feature_names[i] for i in selected_indices]
        
        X_train_opt = X_train_scaled[:, selected_indices]
        X_test_opt = X_test_scaled[:, selected_indices]
        
        # Train Models
        estimators = []
        if XGBOOST_AVAILABLE:
            xgb_clf = xgb.XGBClassifier(n_estimators=300, learning_rate=0.05, max_depth=6, n_jobs=-1)
            estimators.append(('xgb', xgb_clf))
            
        if LIGHTGBM_AVAILABLE:
            lgb_clf = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.05, n_jobs=-1, verbose=-1)
            estimators.append(('lgb', lgb_clf))
            
        ensemble = VotingClassifier(estimators=estimators, voting='soft', n_jobs=-1)
        ensemble.fit(X_train_opt, y_train)
        
        # Evaluate
        preds = ensemble.predict(X_test_opt)
        acc = accuracy_score(y_test, preds)
        logger.info(f"{symbol} Accuracy: {acc:.2%}")
        
        # Save
        joblib.dump(self.scaler, self.models_dir / f"{symbol}_scaler.pkl")
        joblib.dump(ensemble, self.models_dir / f"{symbol}_model.pkl")
        with open(self.models_dir / f"{symbol}_features.json", 'w') as f:
            json.dump(selected_features, f)
            
        self.summary[symbol] = {
            "accuracy": acc,
            "timestamp": datetime.now().isoformat()
        }

    def run(self):
        if not self.connect_mt5(): return
        symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF']
        
        for s in symbols:
            try:
                self.train_symbol(s)
            except Exception as e:
                logger.error(f"Error {s}: {e}")
                
        # Save summary
        with open(self.models_dir / "training_summary.json", 'w') as f:
            json.dump(self.summary, f, indent=2)
            
        mt5.shutdown()

if __name__ == "__main__":
    trainer = RecoveryTrainer()
    trainer.run()
