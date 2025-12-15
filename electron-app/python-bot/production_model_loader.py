"""
PRODUCTION MODEL LOADER (V4 COMPATIBLE)
=======================================
Loads trained production models for live trading.
Supports both V3 and new V4 (Smart) models.
"""

import os
import sys
import warnings

# Fix joblib/loky subprocess warning on Windows
os.environ.setdefault('LOKY_MAX_CPU_COUNT', str(os.cpu_count() or 4))
warnings.filterwarnings('ignore', category=UserWarning, module='joblib')
warnings.filterwarnings('ignore', message='.*CreateProcess.*')

import pickle
import json
import logging
from pathlib import Path
from typing import Dict, Optional, Any
import pandas as pd
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ProductionModelLoader:
    """Loads and manages production models for trading"""
    
    def __init__(self, models_dir: str = "models/production"):
        # Default to standard production folder (where ACTIVATE script puts models)
        self.models_dir = Path(models_dir)
        if not self.models_dir.exists():
            logger.warning(f"Production models dir {self.models_dir} not found. Trying backup...")
            self.models_dir = Path("models/production_v4_SCALPING")
            
        self.models = {}
        self.scalers = {}
        self.feature_names = {} # Important for Feature Selection!
        
    def load_symbol(self, symbol: str) -> bool:
        """
        Load model for a specific symbol
        """
        # V4 naming convention: SYMBOL_model.pkl
        model_file = self.models_dir / f"{symbol}_model.pkl"
        scaler_file = self.models_dir / f"{symbol}_scaler.pkl"
        features_file = self.models_dir / f"{symbol}_features.json"
        
        # V3 naming convention fallback
        if not model_file.exists():
            symbol_dir = self.models_dir / symbol
            model_file = symbol_dir / "xgboost.pkl"
            scaler_file = symbol_dir / "scaler.pkl"
            features_file = symbol_dir / "feature_names.pkl"
            
        if not model_file.exists():
            logger.error(f"[FAIL] No model found for {symbol}")
            return False
            
        try:
            # 1. Load Model
            import joblib
            self.models[symbol] = joblib.load(model_file)
            
            # 2. Load Scaler
            if scaler_file.exists():
                self.scalers[symbol] = joblib.load(scaler_file)
                
            # 3. Load Feature Names (Crucial for V4!)
            if features_file.exists():
                if features_file.suffix == '.json':
                    with open(features_file, 'r') as f:
                        self.feature_names[symbol] = json.load(f)
                else:
                    with open(features_file, 'rb') as f:
                        self.feature_names[symbol] = pickle.load(f)
            
            logger.info(f"[OK] Loaded {symbol} (Features: {len(self.feature_names.get(symbol, []))})")
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Loading {symbol}: {e}")
            return False

    def load_all_symbols(self, symbols: list = None) -> Dict[str, Any]:
        """Load models for multiple symbols"""
        if symbols is None:
            symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF']
            
        logger.info(f"Loading models from: {self.models_dir}")
        
        loaded = {}
        for symbol in symbols:
            if self.load_symbol(symbol):
                loaded[symbol] = True
                
        return loaded
        
    def predict(self, symbol: str, features: pd.DataFrame) -> tuple:
        """
        Make prediction for a symbol
        Returns: (prediction, confidence)
        """
        if symbol not in self.models:
            return 0, 0.0
            
        model = self.models[symbol]
        scaler = self.scalers.get(symbol)
        required_features = self.feature_names.get(symbol)
        
        try:
            # Filter only numeric features (remove timestamps/strings)
            # This prevents "float() argument must be... Timestamp" error
            numeric_features = features.select_dtypes(include=[np.number])
            
            # 1. Scaling (MUST BE FIRST because Scaler was fitted on ALL features)
            if scaler:
                try:
                    # We assume 'numeric_features' has the correct columns in correct order 
                    # (guaranteed by deterministic ProductionFeatureEngineer)
                    X_scaled_array = scaler.transform(numeric_features.values)
                    
                    # Wrap back into DataFrame to allow selection by name
                    features_scaled = pd.DataFrame(X_scaled_array, columns=numeric_features.columns, index=numeric_features.index)
                except ValueError as ve:
                    # Fallback: If column count mismatch, try to select features first (legacy mode)
                    # This handles cases where scaler was fitted on selected features (not V4 standard but possible)
                    logger.warning(f"Scaling failed (mismatch), trying selection first: {ve}")
                    features_scaled = numeric_features
            else:
                features_scaled = numeric_features

            # 2. Feature Selection (V4 Magic)
            if required_features:
                # Create missing columns with 0
                missing = set(required_features) - set(features_scaled.columns)
                for col in missing:
                    features_scaled[col] = 0
                
                # Select ONLY the required features in CORRECT order
                X = features_scaled[required_features].values
            else:
                X = features_scaled.values
                
            # 3. Predict
            prediction = model.predict(X)[0]
            
            # 4. Confidence
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(X)[0]
                confidence = proba.max()
            else:
                confidence = 0.5
                
            return int(prediction), float(confidence)
            
        except Exception as e:
            logger.error(f"Prediction error {symbol}: {e}")
            return 0, 0.0

if __name__ == "__main__":
    loader = ProductionModelLoader()
    loader.load_all_symbols()
