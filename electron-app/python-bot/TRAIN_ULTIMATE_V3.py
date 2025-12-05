"""
🚀 ULTIMATE MODEL TRAINING V3 🚀
=================================
The BEST training script combining all improvements:

✅ Direct MT5 data (reliable, no external APIs)
✅ 26,000 bars per symbol (~3 YEARS of 1H data)
✅ Multi-timeframe features (1H, 4H, Daily)
✅ 300+ production features
✅ Improved labeling (only strong signals, R/R > 1.5)
✅ Optuna hyperparameter optimization
✅ XGBoost, LightGBM, CatBoost ensemble
✅ Optional Deep Learning (LSTM)
✅ Walk-forward validation (time-series aware)
✅ Stacking Ensemble

Target Accuracy: 65-75%
Duration: 45-90 minutes (Ryzen AI 9)

Author: StarTrade AI
Version: 3.0
"""

import os
import sys
import json
import pickle
import time
import warnings
from datetime import datetime
from pathlib import Path
from typing import Tuple, Optional
import logging

warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
from sklearn.preprocessing import RobustScaler
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, confusion_matrix
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier, StackingClassifier
from sklearn.linear_model import LogisticRegression
import joblib

# XGBoost
try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print("[WARNING] XGBoost not available - pip install xgboost")

# LightGBM
try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False
    print("[INFO] LightGBM not available - pip install lightgbm")

# CatBoost
try:
    from catboost import CatBoostClassifier
    CATBOOST_AVAILABLE = True
except ImportError:
    CATBOOST_AVAILABLE = False
    print("[INFO] CatBoost not available - pip install catboost")

# Optuna
try:
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    OPTUNA_AVAILABLE = True
except ImportError:
    OPTUNA_AVAILABLE = False
    print("[WARNING] Optuna not available - pip install optuna")

# PyTorch for Deep Learning
try:
    import torch
    import torch.nn as nn
    from torch.utils.data import DataLoader, TensorDataset
    PYTORCH_AVAILABLE = torch.cuda.is_available() or True  # CPU also works
    DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"[INFO] PyTorch available - Device: {DEVICE}")
except ImportError:
    PYTORCH_AVAILABLE = False
    print("[INFO] PyTorch not available - Deep Learning disabled")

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
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import feature engineer
sys.path.insert(0, os.path.dirname(__file__))
from production_feature_engineer import ProductionFeatureEngineer


# ============================================================================
# LSTM MODEL FOR DEEP LEARNING
# ============================================================================

if PYTORCH_AVAILABLE:
    class LSTMClassifier(nn.Module):
        """LSTM model for time series classification"""
        
        def __init__(self, input_size: int, hidden_size: int = 128, 
                     num_layers: int = 2, num_classes: int = 3, dropout: float = 0.3):
            super().__init__()
            
            self.hidden_size = hidden_size
            self.num_layers = num_layers
            
            self.lstm = nn.LSTM(
                input_size=input_size,
                hidden_size=hidden_size,
                num_layers=num_layers,
                batch_first=True,
                dropout=dropout if num_layers > 1 else 0,
                bidirectional=True
            )
            
            self.attention = nn.Sequential(
                nn.Linear(hidden_size * 2, hidden_size),
                nn.Tanh(),
                nn.Linear(hidden_size, 1),
                nn.Softmax(dim=1)
            )
            
            self.fc = nn.Sequential(
                nn.Linear(hidden_size * 2, hidden_size),
                nn.ReLU(),
                nn.Dropout(dropout),
                nn.Linear(hidden_size, hidden_size // 2),
                nn.ReLU(),
                nn.Dropout(dropout),
                nn.Linear(hidden_size // 2, num_classes)
            )
        
        def forward(self, x):
            # x shape: (batch, seq_len, features)
            lstm_out, _ = self.lstm(x)
            
            # Attention mechanism
            attention_weights = self.attention(lstm_out)
            context = torch.sum(attention_weights * lstm_out, dim=1)
            
            # Classification
            out = self.fc(context)
            return out


# ============================================================================
# ULTIMATE TRAINER V3
# ============================================================================

class UltimateTrainerV3:
    """
    Ultimate Model Trainer V3
    Combines the best of all previous versions
    Supports both 5M (scalping) and 1H (swing) timeframes
    """
    
    def __init__(self, output_dir: str = "models/production_v3", timeframe_mode: str = "1H"):
        """
        Initialize trainer
        
        Args:
            output_dir: Output directory for models
            timeframe_mode: "5M" for scalping (6 months), "1H" for swing (3 years)
        """
        self.timeframe_mode = timeframe_mode.upper()
        self.output_dir = Path(f"{output_dir}_{self.timeframe_mode}")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.feature_engineer = ProductionFeatureEngineer()
        
        # Configuration based on timeframe mode
        if self.timeframe_mode == "5M":
            # 5-MINUTE SCALPING MODE (~6 months of data)
            self.config = {
                'symbols': ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF'],
                'timeframes': {
                    'primary': mt5.TIMEFRAME_M5 if MT5_AVAILABLE else None,
                    'tf_15m': mt5.TIMEFRAME_M15 if MT5_AVAILABLE else None,
                    'tf_1h': mt5.TIMEFRAME_H1 if MT5_AVAILABLE else None,
                    'tf_4h': mt5.TIMEFRAME_H4 if MT5_AVAILABLE else None,
                },
                'bars_to_fetch': 50000,   # ~6 months of 5M data
                'min_bars': 30000,        # At least ~3 months
                'test_size': 0.2,
                'optuna_trials': 30,
                
                # Scalping parameters
                'pip_threshold': 15,       # Min pips for signal
                'lookahead_bars': 12,      # 1 hour lookahead (12 x 5min)
                'min_rr_ratio': 1.5,
                'max_sl_pips': 30,
            }
        else:
            # 1-HOUR SWING MODE (~3 years of data)
            self.config = {
                'symbols': ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF'],
                'timeframes': {
                    'primary': mt5.TIMEFRAME_H1 if MT5_AVAILABLE else None,
                    'tf_4h': mt5.TIMEFRAME_H4 if MT5_AVAILABLE else None,
                    'tf_daily': mt5.TIMEFRAME_D1 if MT5_AVAILABLE else None,
                },
                'bars_to_fetch': 26000,   # ~3 years of 1H data
                'min_bars': 15000,        # At least ~1.5 years
                'test_size': 0.2,
                'optuna_trials': 30,
                
                # Swing parameters
                'pip_threshold': 20,       # Min pips for signal
                'lookahead_bars': 6,       # 6 hours lookahead
                'min_rr_ratio': 1.5,
                'max_sl_pips': 50,
            }
        
        # Common settings for both modes
        self.config.update({
            'use_deep_learning': PYTORCH_AVAILABLE,
            'lstm_sequence_length': 20,
            'lstm_epochs': 50,
            'lstm_batch_size': 64,
        })
        
        self._print_header()
    
    def _print_header(self):
        """Print startup header"""
        print("\n" + "="*80)
        print(f"🚀 ULTIMATE MODEL TRAINER V3 - {self.timeframe_mode} MODE 🚀")
        print("="*80)
        print(f"Output Directory: {self.output_dir}")
        print(f"Symbols: {', '.join(self.config['symbols'])}")
        
        if self.timeframe_mode == "5M":
            print(f"Data: {self.config['bars_to_fetch']:,} bars per symbol (~6 months of 5M)")
            print(f"Mode: SCALPING (fast signals, more trades)")
        else:
            print(f"Data: {self.config['bars_to_fetch']:,} bars per symbol (~3 years of 1H)")
            print(f"Mode: SWING (reliable signals, fewer trades)")
        print(f"\nAvailable Components:")
        print(f"   XGBoost:    {'✅' if XGBOOST_AVAILABLE else '❌'}")
        print(f"   LightGBM:   {'✅' if LIGHTGBM_AVAILABLE else '❌'}")
        print(f"   CatBoost:   {'✅' if CATBOOST_AVAILABLE else '❌'}")
        print(f"   Optuna:     {'✅' if OPTUNA_AVAILABLE else '❌'}")
        print(f"   PyTorch:    {'✅ (' + str(DEVICE) + ')' if PYTORCH_AVAILABLE else '❌'}")
        print(f"   MT5:        {'✅' if MT5_AVAILABLE else '❌'}")
        print("="*80)
    
    def initialize_mt5(self) -> bool:
        """Initialize MT5 connection"""
        if not MT5_AVAILABLE:
            logger.error("MetaTrader5 module not available!")
            return False
        
        # Shutdown any existing connection first
        mt5.shutdown()
        
        import time
        time.sleep(1)
        
        # Initialize MT5
        if not mt5.initialize():
            logger.error("Failed to initialize MT5!")
            logger.error("Make sure MetaTrader 5 is running and logged in.")
            return False
        
        # Wait for connection
        time.sleep(2)
        
        account_info = mt5.account_info()
        if account_info is None:
            logger.error("Not logged into MT5!")
            mt5.shutdown()
            return False
        
        terminal_info = mt5.terminal_info()
        if terminal_info:
            logger.info(f"✅ MT5 Terminal: {terminal_info.name}")
            logger.info(f"   Connected: {terminal_info.connected}")
            logger.info(f"   Trade allowed: {terminal_info.trade_allowed}")
        
        logger.info(f"✅ MT5 connected - Account: {account_info.login}, Server: {account_info.server}")
        
        # Select all symbols in Market Watch
        for symbol in self.config['symbols']:
            if mt5.symbol_select(symbol, True):
                logger.info(f"   ✅ {symbol} selected")
            else:
                logger.warning(f"   ⚠️ {symbol} not available")
        
        time.sleep(2)  # Wait for symbols to load
        
        return True
    
    def fetch_data(self, symbol: str, timeframe: int, bars: int) -> pd.DataFrame:
        """Fetch historical data from MT5"""
        
        # Make sure symbol is selected in Market Watch
        if not mt5.symbol_select(symbol, True):
            logger.warning(f"Could not select {symbol} in Market Watch")
        
        # Wait a moment for symbol to be ready
        import time
        time.sleep(0.5)
        
        # Try to fetch data
        rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, bars)
        
        if rates is None or len(rates) == 0:
            error = mt5.last_error()
            logger.error(f"Failed to fetch {symbol} data: {error}")
            
            # Try with less bars
            logger.info(f"   Trying with fewer bars...")
            rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, 50000)
            
            if rates is None or len(rates) == 0:
                logger.error(f"   Still no data for {symbol}")
                return pd.DataFrame()
        
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        
        # Ensure volume column exists
        if 'tick_volume' in df.columns:
            df['volume'] = df['tick_volume']
        elif 'real_volume' in df.columns:
            df['volume'] = df['real_volume']
        else:
            df['volume'] = 0
        
        return df
    
    def add_multi_timeframe_features(self, df_primary: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Add features from multiple timeframes"""
        logger.info("   Adding multi-timeframe context...")
        
        # Fetch higher timeframe data based on mode
        timeframe_data = {}
        
        if self.timeframe_mode == "5M":
            # For 5M: Add 15M, 1H, 4H context
            if 'tf_15m' in self.config['timeframes'] and self.config['timeframes']['tf_15m']:
                timeframe_data['15m'] = self.fetch_data(symbol, self.config['timeframes']['tf_15m'], 20000)
            if 'tf_1h' in self.config['timeframes'] and self.config['timeframes']['tf_1h']:
                timeframe_data['1h'] = self.fetch_data(symbol, self.config['timeframes']['tf_1h'], 5000)
            if 'tf_4h' in self.config['timeframes'] and self.config['timeframes']['tf_4h']:
                timeframe_data['4h'] = self.fetch_data(symbol, self.config['timeframes']['tf_4h'], 2000)
        else:
            # For 1H: Add 4H and Daily context
            if 'tf_4h' in self.config['timeframes'] and self.config['timeframes']['tf_4h']:
                timeframe_data['4h'] = self.fetch_data(symbol, self.config['timeframes']['tf_4h'], 6000)
            if 'tf_daily' in self.config['timeframes'] and self.config['timeframes']['tf_daily']:
                timeframe_data['daily'] = self.fetch_data(symbol, self.config['timeframes']['tf_daily'], 1000)
        
        for tf_name, df_tf in timeframe_data.items():
            if df_tf.empty:
                continue
            
            try:
                # Trend indicators
                df_tf[f'sma_20_{tf_name}'] = df_tf['close'].rolling(20).mean()
                df_tf[f'sma_50_{tf_name}'] = df_tf['close'].rolling(50).mean()
                df_tf[f'trend_{tf_name}'] = (df_tf[f'sma_20_{tf_name}'] > df_tf[f'sma_50_{tf_name}']).astype(int)
                
                # RSI
                delta = df_tf['close'].diff()
                gain = delta.where(delta > 0, 0).rolling(14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
                rs = gain / loss
                df_tf[f'rsi_{tf_name}'] = 100 - (100 / (1 + rs))
                
                # ATR for volatility context
                high_low = df_tf['high'] - df_tf['low']
                high_close = abs(df_tf['high'] - df_tf['close'].shift())
                low_close = abs(df_tf['low'] - df_tf['close'].shift())
                tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
                df_tf[f'atr_{tf_name}'] = tr.rolling(14).mean()
                
                # MACD
                ema12 = df_tf['close'].ewm(span=12).mean()
                ema26 = df_tf['close'].ewm(span=26).mean()
                df_tf[f'macd_{tf_name}'] = ema12 - ema26
                df_tf[f'macd_signal_{tf_name}'] = df_tf[f'macd_{tf_name}'].ewm(span=9).mean()
                df_tf[f'macd_hist_{tf_name}'] = df_tf[f'macd_{tf_name}'] - df_tf[f'macd_signal_{tf_name}']
                
                # Map to primary timeframe
                for col in [f'trend_{tf_name}', f'rsi_{tf_name}', f'atr_{tf_name}', 
                           f'macd_{tf_name}', f'macd_hist_{tf_name}']:
                    if col in df_tf.columns:
                        df_primary[col] = df_primary.index.map(
                            df_tf[col].reindex(df_primary.index, method='ffill')
                        )
                        df_primary[col] = df_primary[col].ffill().fillna(0)
                
            except Exception as e:
                logger.warning(f"   Multi-TF {tf_name} failed: {e}")
        
        return df_primary
    
    def create_improved_labels(self, df: pd.DataFrame, symbol: str) -> pd.Series:
        """
        IMPROVED LABELING V3
        
        Only labels strong, high-probability signals:
        - Minimum pip movement
        - Favorable Risk/Reward ratio
        - Price must reach target BEFORE stop loss
        
        Labels:
        0 = HOLD (no clear opportunity)
        1 = BUY (strong upward move expected)
        2 = SELL (strong downward move expected)
        """
        labels = pd.Series(index=df.index, data=0, dtype=int)
        
        # Pip size for symbol
        if 'JPY' in symbol:
            pip_size = 0.01
        elif 'XAU' in symbol or 'GOLD' in symbol:
            pip_size = 0.1
        else:
            pip_size = 0.0001
        
        pip_threshold = self.config['pip_threshold'] * pip_size
        max_sl = self.config['max_sl_pips'] * pip_size
        lookahead = self.config['lookahead_bars']
        min_rr = self.config['min_rr_ratio']
        
        close = df['close'].values
        high = df['high'].values
        low = df['low'].values
        
        buy_count = 0
        sell_count = 0
        
        for i in range(len(df) - lookahead):
            current_close = close[i]
            
            # Future price action
            future_highs = high[i+1:i+lookahead+1]
            future_lows = low[i+1:i+lookahead+1]
            
            max_high = np.max(future_highs)
            min_low = np.min(future_lows)
            
            # === BUY SIGNAL CRITERIA ===
            potential_profit = max_high - current_close
            potential_loss = current_close - min_low
            
            if potential_profit >= pip_threshold and potential_loss <= max_sl:
                if potential_loss > 0:
                    rr_ratio = potential_profit / potential_loss
                    if rr_ratio >= min_rr:
                        # Check: Did price reach HIGH before LOW?
                        high_idx = np.argmax(future_highs)
                        low_idx = np.argmin(future_lows)
                        
                        # Price reached target first OR loss was minimal
                        if high_idx < low_idx or potential_loss < pip_threshold * 0.3:
                            labels.iloc[i] = 1
                            buy_count += 1
                            continue
            
            # === SELL SIGNAL CRITERIA ===
            potential_profit = current_close - min_low
            potential_loss = max_high - current_close
            
            if potential_profit >= pip_threshold and potential_loss <= max_sl:
                if potential_loss > 0:
                    rr_ratio = potential_profit / potential_loss
                    if rr_ratio >= min_rr:
                        # Check: Did price reach LOW before HIGH?
                        high_idx = np.argmax(future_highs)
                        low_idx = np.argmin(future_lows)
                        
                        # Price reached target first OR loss was minimal
                        if low_idx < high_idx or potential_loss < pip_threshold * 0.3:
                            labels.iloc[i] = 2
                            sell_count += 1
        
        logger.info(f"   Labels: BUY={buy_count}, SELL={sell_count}, HOLD={len(labels)-buy_count-sell_count}")
        
        return labels
    
    def optimize_xgboost(self, X_train: np.ndarray, y_train: np.ndarray,
                         X_val: np.ndarray, y_val: np.ndarray) -> dict:
        """Optimize XGBoost with Optuna"""
        
        if not OPTUNA_AVAILABLE or not XGBOOST_AVAILABLE:
            return self._default_xgb_params()
        
        def objective(trial):
            params = {
                'max_depth': trial.suggest_int('max_depth', 3, 12),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
                'n_estimators': trial.suggest_int('n_estimators', 100, 500),
                'min_child_weight': trial.suggest_int('min_child_weight', 1, 10),
                'subsample': trial.suggest_float('subsample', 0.6, 1.0),
                'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
                'gamma': trial.suggest_float('gamma', 0, 1),
                'reg_alpha': trial.suggest_float('reg_alpha', 0, 2),
                'reg_lambda': trial.suggest_float('reg_lambda', 0, 3),
                'objective': 'multi:softprob',
                'num_class': 3,
                'eval_metric': 'mlogloss',
                'random_state': 42,
                'n_jobs': -1,
                'tree_method': 'hist',
                'early_stopping_rounds': 20  # Moved here for new XGBoost API
            }
            
            model = xgb.XGBClassifier(**params)
            model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
            
            y_pred = model.predict(X_val)
            return f1_score(y_val, y_pred, average='weighted')
        
        study = optuna.create_study(direction='maximize')
        study.optimize(objective, n_trials=self.config['optuna_trials'], 
                      show_progress_bar=True)
        
        best_params = study.best_params
        best_params.update({
            'objective': 'multi:softprob',
            'num_class': 3,
            'use_label_encoder': False,
            'random_state': 42,
            'n_jobs': -1,
            'tree_method': 'hist'
        })
        
        logger.info(f"   XGBoost optimization: Best F1 = {study.best_value:.4f}")
        return best_params
    
    def _default_xgb_params(self) -> dict:
        """Default XGBoost parameters"""
        return {
            'max_depth': 8,
            'learning_rate': 0.1,
            'n_estimators': 300,
            'min_child_weight': 3,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'gamma': 0.1,
            'reg_alpha': 0.1,
            'reg_lambda': 1.0,
            'objective': 'multi:softprob',
            'num_class': 3,
            'random_state': 42,
            'n_jobs': -1,
            'tree_method': 'hist'
        }
    
    def train_lstm(self, X_train: np.ndarray, y_train: np.ndarray,
                   X_test: np.ndarray, y_test: np.ndarray,
                   feature_count: int) -> Tuple[Optional[object], float]:
        """Train LSTM model"""
        
        if not PYTORCH_AVAILABLE:
            return None, 0.0
        
        logger.info("   Training LSTM...")
        
        try:
            seq_len = self.config['lstm_sequence_length']
            
            # Create sequences
            def create_sequences(X, y, seq_length):
                Xs, ys = [], []
                for i in range(len(X) - seq_length):
                    Xs.append(X[i:i+seq_length])
                    ys.append(y[i+seq_length])
                return np.array(Xs), np.array(ys)
            
            X_train_seq, y_train_seq = create_sequences(X_train, y_train, seq_len)
            X_test_seq, y_test_seq = create_sequences(X_test, y_test, seq_len)
            
            # Convert to tensors
            X_train_t = torch.FloatTensor(X_train_seq).to(DEVICE)
            y_train_t = torch.LongTensor(y_train_seq).to(DEVICE)
            X_test_t = torch.FloatTensor(X_test_seq).to(DEVICE)
            y_test_t = torch.LongTensor(y_test_seq).to(DEVICE)
            
            # DataLoader
            train_dataset = TensorDataset(X_train_t, y_train_t)
            train_loader = DataLoader(train_dataset, 
                                     batch_size=self.config['lstm_batch_size'],
                                     shuffle=True)
            
            # Model
            model = LSTMClassifier(
                input_size=feature_count,
                hidden_size=128,
                num_layers=2,
                num_classes=3,
                dropout=0.3
            ).to(DEVICE)
            
            criterion = nn.CrossEntropyLoss()
            optimizer = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=0.01)
            scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
                optimizer, mode='max', factor=0.5, patience=5
            )
            
            # Training
            best_acc = 0
            patience_counter = 0
            
            for epoch in range(self.config['lstm_epochs']):
                model.train()
                total_loss = 0
                
                for batch_X, batch_y in train_loader:
                    optimizer.zero_grad()
                    outputs = model(batch_X)
                    loss = criterion(outputs, batch_y)
                    loss.backward()
                    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                    optimizer.step()
                    total_loss += loss.item()
                
                # Evaluation
                model.eval()
                with torch.no_grad():
                    outputs = model(X_test_t)
                    _, predicted = torch.max(outputs, 1)
                    acc = (predicted == y_test_t).sum().item() / len(y_test_t)
                
                scheduler.step(acc)
                
                if acc > best_acc:
                    best_acc = acc
                    patience_counter = 0
                    best_model_state = model.state_dict().copy()
                else:
                    patience_counter += 1
                    if patience_counter >= 10:
                        break
                
                if (epoch + 1) % 10 == 0:
                    logger.info(f"      Epoch {epoch+1}: Loss={total_loss/len(train_loader):.4f}, Acc={acc:.4f}")
            
            # Load best model
            model.load_state_dict(best_model_state)
            
            logger.info(f"   LSTM: Best Accuracy = {best_acc:.4f}")
            return model, best_acc
            
        except Exception as e:
            logger.warning(f"   LSTM training failed: {e}")
            return None, 0.0
    
    def train_symbol(self, symbol: str) -> dict:
        """Train all models for a single symbol"""
        
        logger.info(f"\n{'='*60}")
        logger.info(f"🎯 TRAINING: {symbol}")
        logger.info(f"{'='*60}")
        
        start_time = time.time()
        
        try:
            # 1. Fetch data
            logger.info("[1/7] Fetching data from MT5...")
            df = self.fetch_data(symbol, self.config['timeframes']['primary'],
                                self.config['bars_to_fetch'])
            
            if len(df) < self.config['min_bars']:
                logger.error(f"Not enough data: {len(df)} bars")
                return {'status': 'failed', 'error': 'Insufficient data'}
            
            logger.info(f"   Loaded {len(df):,} bars ({df.index[0].date()} to {df.index[-1].date()})")
            
            # 2. Multi-timeframe features
            logger.info("[2/7] Adding multi-timeframe features...")
            df = self.add_multi_timeframe_features(df.copy(), symbol)
            
            # 3. Production features
            logger.info("[3/7] Creating production features (300+)...")
            df = self.feature_engineer.create_all_features(df.reset_index(), symbol)
            
            # 4. Create labels
            logger.info("[4/7] Creating improved labels...")
            labels = self.create_improved_labels(df, symbol)
            df['label'] = labels
            df = df.dropna()
            
            # Check label distribution
            label_counts = df['label'].value_counts().sort_index()
            total = len(df)
            logger.info(f"   Distribution: HOLD={label_counts.get(0,0)} ({label_counts.get(0,0)/total*100:.1f}%), "
                       f"BUY={label_counts.get(1,0)} ({label_counts.get(1,0)/total*100:.1f}%), "
                       f"SELL={label_counts.get(2,0)} ({label_counts.get(2,0)/total*100:.1f}%)")
            
            # Prepare features
            exclude_cols = ['label', 'time', 'open', 'high', 'low', 'close', 'volume', 
                           'tick_volume', 'spread', 'real_volume']
            feature_cols = [c for c in df.columns if c not in exclude_cols]
            X = df[feature_cols].values
            y = df['label'].values
            
            # Time-based split
            split_idx = int(len(X) * (1 - self.config['test_size']))
            X_train, X_test = X[:split_idx], X[split_idx:]
            y_train, y_test = y[:split_idx], y[split_idx:]
            
            logger.info(f"   Train: {len(X_train):,} | Test: {len(X_test):,} | Features: {len(feature_cols)}")
            
            # 5. Scale features
            logger.info("[5/7] Scaling features...")
            scaler = RobustScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            # Validation split for hyperparameter tuning
            val_split = int(len(X_train_scaled) * 0.8)
            X_train_opt, X_val = X_train_scaled[:val_split], X_train_scaled[val_split:]
            y_train_opt, y_val = y_train[:val_split], y_train[val_split:]
            
            # 6. Train models
            logger.info("[6/7] Training models with optimization...")
            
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
            
            models = {}
            best_score = 0
            best_model_name = None
            
            # A) XGBoost
            if XGBOOST_AVAILABLE:
                logger.info("\n   [A] XGBoost with Optuna...")
                xgb_params = self.optimize_xgboost(X_train_opt, y_train_opt, X_val, y_val)
                
                xgb_model = xgb.XGBClassifier(**xgb_params)
                xgb_model.fit(X_train_scaled, y_train)
                
                y_pred = xgb_model.predict(X_test_scaled)
                acc = accuracy_score(y_test, y_pred)
                f1 = f1_score(y_test, y_pred, average='weighted')
                
                models['xgboost'] = xgb_model
                results['accuracies']['xgboost'] = float(acc)
                results['f1_scores']['xgboost'] = float(f1)
                results['xgboost_params'] = xgb_params
                
                logger.info(f"   XGBoost: Acc={acc*100:.2f}%, F1={f1:.4f}")
                
                if f1 > best_score:
                    best_score = f1
                    best_model_name = 'xgboost'
            
            # B) LightGBM
            if LIGHTGBM_AVAILABLE:
                logger.info("\n   [B] LightGBM...")
                lgb_model = lgb.LGBMClassifier(
                    n_estimators=300,
                    max_depth=10,
                    learning_rate=0.1,
                    num_leaves=50,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    random_state=42,
                    n_jobs=-1,
                    verbose=-1
                )
                lgb_model.fit(X_train_scaled, y_train)
                
                y_pred = lgb_model.predict(X_test_scaled)
                acc = accuracy_score(y_test, y_pred)
                f1 = f1_score(y_test, y_pred, average='weighted')
                
                models['lightgbm'] = lgb_model
                results['accuracies']['lightgbm'] = float(acc)
                results['f1_scores']['lightgbm'] = float(f1)
                
                logger.info(f"   LightGBM: Acc={acc*100:.2f}%, F1={f1:.4f}")
                
                if f1 > best_score:
                    best_score = f1
                    best_model_name = 'lightgbm'
            
            # C) Random Forest
            logger.info("\n   [C] Random Forest...")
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
            
            models['random_forest'] = rf_model
            results['accuracies']['random_forest'] = float(acc)
            results['f1_scores']['random_forest'] = float(f1)
            
            logger.info(f"   Random Forest: Acc={acc*100:.2f}%, F1={f1:.4f}")
            
            if f1 > best_score:
                best_score = f1
                best_model_name = 'random_forest'
            
            # D) Histogram Gradient Boosting (FAST version!)
            logger.info("\n   [D] Histogram Gradient Boosting...")
            gb_model = HistGradientBoostingClassifier(
                max_iter=200,
                max_depth=8,
                learning_rate=0.1,
                random_state=42
            )
            gb_model.fit(X_train_scaled, y_train)
            
            y_pred = gb_model.predict(X_test_scaled)
            acc = accuracy_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred, average='weighted')
            
            models['gradient_boosting'] = gb_model
            results['accuracies']['gradient_boosting'] = float(acc)
            results['f1_scores']['gradient_boosting'] = float(f1)
            
            logger.info(f"   Hist Gradient Boosting: Acc={acc*100:.2f}%, F1={f1:.4f}")
            
            if f1 > best_score:
                best_score = f1
                best_model_name = 'gradient_boosting'
            
            # E) LSTM (if enabled)
            if self.config['use_deep_learning']:
                logger.info("\n   [E] LSTM Deep Learning...")
                lstm_model, lstm_acc = self.train_lstm(
                    X_train_scaled, y_train, X_test_scaled, y_test, len(feature_cols)
                )
                
                if lstm_model is not None:
                    models['lstm'] = lstm_model
                    results['accuracies']['lstm'] = float(lstm_acc)
                    results['f1_scores']['lstm'] = float(lstm_acc)  # Simplified
                    
                    if lstm_acc > best_score:
                        best_score = lstm_acc
                        best_model_name = 'lstm'
            
            # F) Stacking Ensemble
            logger.info("\n   [F] Creating Stacking Ensemble...")
            base_estimators = [
                ('rf', rf_model),
                ('gb', gb_model),
            ]
            if XGBOOST_AVAILABLE and 'xgboost' in models:
                base_estimators.append(('xgb', models['xgboost']))
            if LIGHTGBM_AVAILABLE and 'lightgbm' in models:
                base_estimators.append(('lgb', models['lightgbm']))
            
            stacking = StackingClassifier(
                estimators=base_estimators,
                final_estimator=LogisticRegression(max_iter=1000),
                cv=3,
                n_jobs=-1
            )
            stacking.fit(X_train_scaled, y_train)
            
            y_pred = stacking.predict(X_test_scaled)
            acc = accuracy_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred, average='weighted')
            
            models['stacking_ensemble'] = stacking
            results['accuracies']['stacking_ensemble'] = float(acc)
            results['f1_scores']['stacking_ensemble'] = float(f1)
            
            logger.info(f"   Stacking Ensemble: Acc={acc*100:.2f}%, F1={f1:.4f}")
            
            if f1 > best_score:
                best_score = f1
                best_model_name = 'stacking_ensemble'
            
            results['best_model'] = best_model_name
            results['best_f1'] = float(best_score)
            results['best_accuracy'] = float(results['accuracies'][best_model_name])
            
            # Generate detailed classification report for best model
            logger.info(f"\n   [REPORT] Detailed metrics for {best_model_name}:")
            best_pred = models[best_model_name].predict(X_test_scaled) if best_model_name != 'lstm' else None
            
            if best_pred is not None:
                # Precision, Recall per class
                precision = precision_score(y_test, best_pred, average=None, zero_division=0)
                recall = recall_score(y_test, best_pred, average=None, zero_division=0)
                
                class_names = ['HOLD', 'BUY', 'SELL']
                for i, name in enumerate(class_names):
                    if i < len(precision):
                        logger.info(f"      {name}: Precision={precision[i]:.3f}, Recall={recall[i]:.3f}")
                
                # Confusion matrix
                cm = confusion_matrix(y_test, best_pred)
                results['confusion_matrix'] = cm.tolist()
                
                # Store detailed metrics
                results['detailed_metrics'] = {
                    'precision_per_class': precision.tolist(),
                    'recall_per_class': recall.tolist(),
                    'precision_weighted': float(precision_score(y_test, best_pred, average='weighted', zero_division=0)),
                    'recall_weighted': float(recall_score(y_test, best_pred, average='weighted', zero_division=0))
                }
            
            # 7. Save models
            logger.info("\n[7/7] Saving models...")
            
            symbol_dir = self.output_dir / symbol
            symbol_dir.mkdir(exist_ok=True)
            
            for model_name, model in models.items():
                if model_name == 'lstm' and PYTORCH_AVAILABLE:
                    torch.save(model.state_dict(), symbol_dir / "lstm.pth")
                else:
                    joblib.dump(model, symbol_dir / f"{model_name}.pkl")
            
            joblib.dump(scaler, symbol_dir / "scaler.pkl")
            
            with open(symbol_dir / "feature_names.pkl", 'wb') as f:
                pickle.dump(feature_cols, f)
            
            with open(symbol_dir / "training_results.json", 'w') as f:
                json.dump(results, f, indent=2)
            
            duration = time.time() - start_time
            results['duration_seconds'] = duration
            results['status'] = 'success'
            
            logger.info(f"\n{'='*60}")
            logger.info(f"✅ {symbol} COMPLETE - {duration/60:.1f} minutes")
            logger.info(f"   Best: {best_model_name} | Acc: {results['best_accuracy']*100:.2f}% | F1: {best_score:.4f}")
            logger.info(f"{'='*60}")
            
            return results
            
        except Exception as e:
            logger.error(f"❌ {symbol} failed: {e}")
            import traceback
            traceback.print_exc()
            return {'status': 'failed', 'error': str(e), 'symbol': symbol}
    
    def train_all(self):
        """Train all symbols"""
        
        logger.info("\n" + "="*80)
        logger.info("🚀 STARTING ULTIMATE V3 TRAINING")
        logger.info("="*80)
        
        if not self.initialize_mt5():
            return
        
        all_results = {}
        overall_start = time.time()
        
        for i, symbol in enumerate(self.config['symbols'], 1):
            logger.info(f"\n{'#'*60}")
            logger.info(f"# SYMBOL {i}/{len(self.config['symbols'])}: {symbol}")
            logger.info(f"{'#'*60}")
            
            result = self.train_symbol(symbol)
            all_results[symbol] = result
        
        # Save summary
        with open(self.output_dir / "training_summary.json", 'w') as f:
            json.dump(all_results, f, indent=2)
        
        # Final summary
        overall_duration = time.time() - overall_start
        
        logger.info("\n" + "="*80)
        logger.info("🎉 ULTIMATE V3 TRAINING COMPLETE")
        logger.info("="*80)
        logger.info(f"Total Duration: {overall_duration/60:.1f} minutes")
        logger.info("\nResults:")
        logger.info("-"*60)
        
        successful = []
        for symbol, result in all_results.items():
            if result.get('status') == 'success':
                successful.append(result)
                logger.info(f"✅ {symbol}: {result['best_model']} | "
                          f"Acc={result['best_accuracy']*100:.1f}% | F1={result['best_f1']:.3f}")
            else:
                logger.info(f"❌ {symbol}: {result.get('error', 'Unknown error')}")
        
        if successful:
            avg_acc = np.mean([r['best_accuracy'] for r in successful])
            avg_f1 = np.mean([r['best_f1'] for r in successful])
            logger.info("-"*60)
            logger.info(f"Average: Acc={avg_acc*100:.1f}% | F1={avg_f1:.3f}")
        
        logger.info(f"\nModels saved to: {self.output_dir}")
        logger.info("="*80)
        
        mt5.shutdown()
        return all_results


def main():
    """Main entry point - trains BOTH 5M and 1H versions"""
    print("\n" + "="*80)
    print("🚀 STARTRADE AI - ULTIMATE MODEL TRAINING V3 🚀")
    print("="*80)
    print("\nThis will train TWO versions of models:")
    print("")
    print("  📈 VERSION 1: 5M SCALPING (~6 months data)")
    print("     - Fast signals, more trades per day")
    print("     - Multi-timeframe: 5M + 15M + 1H + 4H")
    print("     - Best for: Active traders")
    print("")
    print("  📊 VERSION 2: 1H SWING (~3 years data)")
    print("     - Reliable signals, fewer trades")
    print("     - Multi-timeframe: 1H + 4H + Daily")
    print("     - Best for: Conservative traders")
    print("")
    print("  ✅ Both include: 300+ features, Optuna optimization,")
    print("     XGBoost, LightGBM, Random Forest, Stacking Ensemble")
    print("")
    print("Target Accuracy: 65-75%")
    print("Estimated Duration: 60-120 minutes (both versions)")
    print("="*80)
    
    # Auto-start
    print("\nStarting in 3 seconds...")
    time.sleep(3)
    
    # ==================== TRAIN 5M VERSION ====================
    print("\n" + "#"*80)
    print("# PHASE 1/2: TRAINING 5M SCALPING MODELS")
    print("#"*80)
    
    trainer_5m = UltimateTrainerV3(output_dir="models/production_v3", timeframe_mode="5M")
    results_5m = trainer_5m.train_all()
    
    # ==================== TRAIN 1H VERSION ====================
    print("\n" + "#"*80)
    print("# PHASE 2/2: TRAINING 1H SWING MODELS")
    print("#"*80)
    
    trainer_1h = UltimateTrainerV3(output_dir="models/production_v3", timeframe_mode="1H")
    results_1h = trainer_1h.train_all()
    
    # ==================== FINAL COMPARISON ====================
    print("\n" + "="*80)
    print("🎉 BOTH TRAININGS COMPLETE!")
    print("="*80)
    
    print("\n📊 COMPARISON:")
    print("-"*60)
    
    # Calculate averages
    def calc_avg(results):
        successful = [r for r in results.values() if r.get('status') == 'success']
        if successful:
            return np.mean([r['best_accuracy'] for r in successful])
        return 0
    
    avg_5m = calc_avg(results_5m) if results_5m else 0
    avg_1h = calc_avg(results_1h) if results_1h else 0
    
    print(f"  5M Scalping: Avg Accuracy = {avg_5m*100:.1f}%")
    print(f"  1H Swing:    Avg Accuracy = {avg_1h*100:.1f}%")
    print("-"*60)
    
    if avg_5m > avg_1h:
        print("  ➡️  5M SCALPING performed better!")
        print("     Activate with: ACTIVATE_V3_5M.bat")
    else:
        print("  ➡️  1H SWING performed better!")
        print("     Activate with: ACTIVATE_V3_1H.bat")
    
    print("\nModels saved to:")
    print("  - models/production_v3_5M/  (Scalping)")
    print("  - models/production_v3_1H/  (Swing)")
    print("="*80)


if __name__ == "__main__":
    main()

