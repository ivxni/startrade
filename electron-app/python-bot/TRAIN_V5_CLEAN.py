"""
🚀 CLEAN MODEL TRAINING V5 (V5.2) 🚀
====================================
Focus: FEATURE DIET & CLASS BALANCING
"""
import os
import sys
import json
import warnings
from datetime import datetime
from pathlib import Path
import logging
import numpy as np
import pandas as pd
from sklearn.preprocessing import RobustScaler
from sklearn.metrics import accuracy_score, classification_report
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.feature_selection import SelectFromModel
from sklearn.utils.class_weight import compute_sample_weight
import joblib

# Suppress Warnings
warnings.filterwarnings('ignore')
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3' 
os.environ['LOKY_MAX_CPU_COUNT'] = str(os.cpu_count() or 4)

# XGBoost / LightGBM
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

# MetaTrader 5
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
        logging.FileHandler("training_v5_clean.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("CleanTrainerV5")

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.append(os.path.dirname(__file__))

try:
    from production_feature_engineer import ProductionFeatureEngineer
except ImportError:
    # Fallback if running from root
    sys.path.append('electron-app/python-bot')
    from production_feature_engineer import ProductionFeatureEngineer

class CleanTrainerV5:
    def __init__(self):
        self.mode = "CLEAN"
        # Adjusted path logic for robustness
        # Assuming run from workspace root or python-bot dir
        if os.path.exists("electron-app"):
             self.models_dir = Path(f"electron-app/python-bot/models/production_v5_clean")
        elif os.path.exists("models"):
             self.models_dir = Path(f"models/production_v5_clean")
        else:
             # Fallback absolute
             self.models_dir = Path(r"C:\Users\angel\Desktop\startrade\electron-app\python-bot\models\production_v5_clean")
             
        self.models_dir.mkdir(parents=True, exist_ok=True)
        print(f"Models directory: {self.models_dir}")
        
        self.timeframe = mt5.TIMEFRAME_M5
        self.bars_count = 150000 
        self.prediction_horizon = 6  # 30 min (6 bars)
        self.min_pips_target = 7.0
            
        self.feature_engineer = ProductionFeatureEngineer()
        self.scaler = RobustScaler()
        
    def connect_mt5(self) -> bool:
        if not MT5_AVAILABLE: 
            print("MT5 Not Available (Import Failed)")
            return False
        if not mt5.initialize():
            print("MT5 Initialize Failed")
            return False
        return True

    def resolve_symbol(self, requested_symbol: str):
        info = mt5.symbol_info(requested_symbol)
        if info: return requested_symbol
        all_symbols = mt5.symbols_get()
        if not all_symbols: return None
        for s in all_symbols:
            if s.name.startswith(requested_symbol):
                return s.name
        return None

    def fetch_data(self, symbol: str) -> pd.DataFrame:
        if not mt5.symbol_select(symbol, True): 
            print(f"Failed to select {symbol}")
            return pd.DataFrame()
        
        # Retry logic
        import time
        max_retries = 5
        rates = None
        
        # Warmup
        mt5.copy_rates_from_pos(symbol, self.timeframe, 0, 100)
        
        counts = [self.bars_count, 100000, 50000, 10000]
        
        for count in counts:
            for attempt in range(max_retries):
                rates = mt5.copy_rates_from_pos(symbol, self.timeframe, 0, count)
                if rates is not None and len(rates) > 1000:
                    break
                print(f"Waiting for data {symbol} ({count})... {attempt+1}/{max_retries}")
                time.sleep(1.0)
            if rates is not None and len(rates) > 1000:
                break
                
        if rates is None or len(rates) < 1000:
            return pd.DataFrame()
            
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df = df[['time', 'open', 'high', 'low', 'close', 'tick_volume']]
        df.columns = ['time', 'open', 'high', 'low', 'close', 'volume']
        return df

    def create_target(self, df: pd.DataFrame, symbol: str) -> pd.Series:
        symbol_info = mt5.symbol_info(symbol)
        point = symbol_info.point if symbol_info else 0.00001
        
        future_close = df['close'].shift(-self.prediction_horizon)
        change_pips = (future_close - df['close']) / point / 10 
        
        conditions = [
            (change_pips > self.min_pips_target),  # 1: BUY
            (change_pips < -self.min_pips_target)  # 2: SELL
        ]
        choices = [1, 2]
        
        targets = np.select(conditions, choices, default=0) # 0: HOLD
        return pd.Series(targets, index=df.index)

    def select_best_features(self, X, y, feature_names, max_features=30):
        # STRICT Feature Diet: Top 30 features only
        logger.info(f"   [RFE] Reducing features from {X.shape[1]} to {max_features}...")
        
        selector_model = RandomForestClassifier(n_estimators=50, max_depth=5, n_jobs=-1, random_state=42)
        selector = SelectFromModel(selector_model, max_features=max_features, threshold=-np.inf)
        selector.fit(X, y)
        
        selected_indices = selector.get_support(indices=True)
        selected_features = [feature_names[i] for i in selected_indices]
        
        logger.info(f"   [RFE] Selected {len(selected_features)} features")
        return X[:, selected_indices], selected_features

    def train_symbol(self, symbol: str):
        broker_symbol = self.resolve_symbol(symbol)
        if not broker_symbol: 
            print(f"Skipping {symbol} - Not found")
            return

        logger.info(f"[{symbol}] Training CLEAN V5 model...")
        
        # 1. Data
        df = self.fetch_data(broker_symbol)
        if df.empty: 
            print(f"No data for {symbol}")
            return
        
        # 2. Features
        try:
            df_features = self.feature_engineer.create_all_features(df, symbol)
            df_features.dropna(inplace=True)
        except Exception as e:
            print(f"Feature engineering failed for {symbol}: {e}")
            return
        
        # 3. Target
        y = self.create_target(df_features, broker_symbol)
        
        # Align
        valid_idx = y.index.intersection(df_features.index)
        X_raw = df_features.loc[valid_idx].drop(columns=['time', 'open', 'high', 'low', 'close', 'volume'], errors='ignore')
        y = y.loc[valid_idx]
        
        # Shift
        X_raw = X_raw.iloc[:-self.prediction_horizon]
        y = y.iloc[:-self.prediction_horizon]
        
        feature_names = list(X_raw.columns)
        X_raw = X_raw.values
        
        # 4. Split
        split_idx = int(len(X_raw) * 0.85)
        X_train, X_test = X_raw[:split_idx], X_raw[split_idx:]
        y_train, y_test = y[:split_idx], y[split_idx:]
        
        # 5. Scale
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # 6. Feature Selection (DIET)
        X_train_opt, selected_features = self.select_best_features(X_train_scaled, y_train, feature_names)
        X_test_opt = self.scaler.transform(X_test)[:, [feature_names.index(f) for f in selected_features]]
        
        # 7. Class Balancing (Sample Weights)
        # Calculate weights for XGBoost
        try:
            sample_weights = compute_sample_weight(class_weight='balanced', y=y_train)
        except:
            sample_weights = None
        
        # 8. Training
        estimators = []
        if XGBOOST_AVAILABLE:
            xgb_model = xgb.XGBClassifier(
                n_estimators=500, learning_rate=0.03, max_depth=5, 
                subsample=0.8, colsample_bytree=0.8, n_jobs=-1, random_state=42
            )
            # Fit with weights
            xgb_model.fit(X_train_opt, y_train, sample_weight=sample_weights, verbose=False)
            estimators.append(('xgb', xgb_model))
            
        if LIGHTGBM_AVAILABLE:
            lgb_model = lgb.LGBMClassifier(
                n_estimators=500, learning_rate=0.03, num_leaves=31,
                n_jobs=-1, random_state=42, verbose=-1, class_weight='balanced'
            )
            lgb_model.fit(X_train_opt, y_train)
            estimators.append(('lgb', lgb_model))
            
        # Ensemble (Voting)
        if not estimators:
            print("No Boosting models available, using RF")
            rf = RandomForestClassifier(n_estimators=100)
            rf.fit(X_train_opt, y_train)
            estimators.append(('rf', rf))

        ensemble = VotingClassifier(estimators=estimators, voting='soft', n_jobs=-1)
        # We try to fit ensemble. Note: VotingClassifier in recent sklearn supports sample_weight.
        try:
            ensemble.fit(X_train_opt, y_train, sample_weight=sample_weights)
        except:
            ensemble.fit(X_train_opt, y_train) # Fallback
        
        # 9. Eval
        preds = ensemble.predict(X_test_opt)
        acc = accuracy_score(y_test, preds)
        logger.info(f"[{symbol}] Accuracy: {acc:.2%}")
        # print(classification_report(y_test, preds, target_names=['HOLD', 'BUY', 'SELL']))
        
        # 10. Save
        joblib.dump(self.scaler, self.models_dir / f"{symbol}_scaler.pkl")
        joblib.dump(ensemble, self.models_dir / f"{symbol}_model.pkl")
        with open(self.models_dir / f"{symbol}_features.json", 'w') as f:
            json.dump(selected_features, f)

    def run(self):
        if not self.connect_mt5(): return
        symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF']
        for s in symbols:
            try:
                self.train_symbol(s)
            except Exception as e:
                logger.error(f"Error {s}: {e}")
                import traceback
                traceback.print_exc()
        mt5.shutdown()

if __name__ == "__main__":
    print("Starting Clean Trainer V5...")
    trainer = CleanTrainerV5()
    trainer.run()
    print("Training Complete.")
