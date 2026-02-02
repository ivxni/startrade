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
        # Handle PyInstaller frozen state
        if getattr(sys, 'frozen', False):
            # If frozen, look in the temp folder where PyInstaller unpacks files
            base_path = sys._MEIPASS
            self.models_dir = Path(base_path) / "models" / "production"
            logger.info(f"Running in Frozen Mode. Models dir: {self.models_dir}")
        else:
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
            numeric_features = features.select_dtypes(include=[np.number])
            
            # CRITICAL FIX FOR V4/V5 COMPATIBILITY (Resilient Loading)
            # Scenario: Scaler was trained on ALL 198 features, but Model uses only selected 80.
            # We must Scale FIRST (full set), THEN Filter (subset).
            
            X_input = numeric_features
            
            # Check dimensions
            scaler_needs = 0
            if scaler and hasattr(scaler, 'n_features_in_'):
                scaler_needs = scaler.n_features_in_
            
            model_needs_subset = False
            if required_features and scaler_needs > 0:
                # RELAXED CONDITION: If input has ENOUGH features (>= scaler needs)
                # This handles cases where Feature Engineer produces 200+ features, Scaler needs 198, and Model needs 80
                if len(required_features) != scaler_needs and X_input.shape[1] >= scaler_needs:
                    logger.info(f"[ADAPT] Adaptation: Scaling full set ({scaler_needs}), then selecting subset ({len(required_features)})")
                    model_needs_subset = True
            
            # 1. SCALING PHASE
            if scaler:
                try:
                    # If we need to scale full set first
                    if model_needs_subset:
                        # Scale the FULL input (or the first N columns the scaler expects)
                        # Use iloc to be safe if input has MORE features than scaler needs
                        X_to_scale = X_input.iloc[:, :scaler_needs]
                        X_scaled_array = scaler.transform(X_to_scale.values)
                        
                        # Convert back to DataFrame to allow column selection by name
                        # We use the columns from X_to_scale to keep names aligned
                        X_scaled_df = pd.DataFrame(X_scaled_array, columns=X_to_scale.columns, index=X_to_scale.index)
                        
                        # NOW select the subset for the model
                        # Note: This assumes required_features are present in the first scaler_needs columns
                        # If not, we might need to look at original X_input again, but scaled values are tricky then.
                        # For now, we assume standard feature order preservation.
                        available_features = [f for f in required_features if f in X_scaled_df.columns]
                        if len(available_features) < len(required_features):
                             logger.warning(f"[WARN] Missing features after scaling: {set(required_features) - set(available_features)}")
                        
                        X = X_scaled_df[available_features].values
                    
                    else:
                        # Standard case: Filter first, then scale
                        # Or if feature counts match perfectly
                        if required_features:
                            # Create missing cols if needed
                            missing = set(required_features) - set(X_input.columns)
                            for col in missing: X_input[col] = 0
                            X_input = X_input[required_features]
                            
                        X_scaled_array = scaler.transform(X_input.values)
                        X = X_scaled_array
                        
                except Exception as ve:
                    logger.warning(f"Scaling failed: {ve}")
                    # Fallback: Try to just use what we have
                    if required_features:
                         X = X_input[required_features].values
                    else:
                         X = X_input.values
            else:
                # No scaler
                if required_features:
                    missing = set(required_features) - set(X_input.columns)
                    for col in missing: X_input[col] = 0
                    X = X_input[required_features].values
                else:
                    X = X_input.values
                
            # 4. Predict
            prediction = model.predict(X)[0]
            
            # 5. Confidence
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
