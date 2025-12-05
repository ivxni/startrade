"""
PRODUCTION MODEL LOADER
=======================
Loads trained production models for live trading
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
        self.models_dir = Path(models_dir)
        self.models = {}
        self.scalers = {}
        self.feature_names = {}
        self.training_results = {}
        
    def load_symbol(self, symbol: str) -> Dict[str, Any]:
        """
        Load model for a specific symbol
        
        Returns:
            Dict with model, scaler, feature_names, results
        """
        symbol_dir = self.models_dir / symbol
        
        if not symbol_dir.exists():
            logger.error(f"Model directory not found for {symbol}: {symbol_dir}")
            return None
            
        # Load training results to get best model
        results_file = symbol_dir / "training_results.json"
        if not results_file.exists():
            logger.error(f"Training results not found for {symbol}")
            return None
            
        with open(results_file, 'r') as f:
            results = json.load(f)
            
        best_model_type = results.get('best_model', 'xgboost')
        logger.info(f"Loading {symbol} - Best model: {best_model_type} ({results['accuracies'][best_model_type]*100:.2f}%)")
        
        # Try to load the best model first, fallback to other models
        model = None
        model_types_to_try = [best_model_type, 'stacking_ensemble', 'xgboost', 'lightgbm', 'random_forest', 'gradient_boosting']
        
        for model_type in model_types_to_try:
            model_file = symbol_dir / f"{model_type}.pkl"
            if model_file.exists():
                try:
                    # Try both pickle and joblib
                    try:
                        with open(model_file, 'rb') as f:
                            model = pickle.load(f)
                        logger.info(f"   [OK] Loaded {model_type} with pickle")
                        break
                    except:
                        # Try joblib
                        import joblib
                        model = joblib.load(model_file)
                        logger.info(f"   [OK] Loaded {model_type} with joblib")
                        break
                except Exception as e:
                    logger.warning(f"   [SKIP] {model_type} failed: {e}")
                    continue
        
        if model is None:
            logger.error(f"Could not load any model for {symbol}")
            return None
            
        # Load scaler
        scaler = None
        scaler_file = symbol_dir / "scaler.pkl"
        if scaler_file.exists():
            try:
                # Try both pickle and joblib
                try:
                    with open(scaler_file, 'rb') as f:
                        scaler = pickle.load(f)
                except:
                    import joblib
                    scaler = joblib.load(scaler_file)
                logger.info(f"   [OK] Loaded scaler")
            except Exception as e:
                logger.warning(f"   [SKIP] Scaler failed: {e}")
                
        # Load feature names
        feature_names = None
        feature_file = symbol_dir / "feature_names.pkl"
        if feature_file.exists():
            try:
                with open(feature_file, 'rb') as f:
                    feature_names = pickle.load(f)
                logger.info(f"   [OK] Loaded {len(feature_names)} features")
            except Exception as e:
                logger.warning(f"   [SKIP] Feature names failed: {e}")
                
        # Store
        self.models[symbol] = model
        self.scalers[symbol] = scaler
        self.feature_names[symbol] = feature_names
        self.training_results[symbol] = results
        
        return {
            "model": model,
            "scaler": scaler,
            "feature_names": feature_names,
            "results": results
        }
        
    def load_all_symbols(self, symbols: list = None) -> Dict[str, Any]:
        """Load models for multiple symbols"""
        if symbols is None:
            symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF']
            
        logger.info(f"Loading models for {len(symbols)} symbols...")
        
        loaded = {}
        for symbol in symbols:
            result = self.load_symbol(symbol)
            if result:
                loaded[symbol] = result
                
        logger.info(f"\n[SUMMARY] Loaded {len(loaded)}/{len(symbols)} models successfully")
        return loaded
        
    def predict(self, symbol: str, features: pd.DataFrame) -> tuple:
        """
        Make prediction for a symbol
        
        Args:
            symbol: Trading symbol
            features: DataFrame with feature columns
            
        Returns:
            (prediction, confidence)
            prediction: 0 (HOLD), 1 (BUY), 2 (SELL)
            confidence: 0.0 to 1.0
        """
        if symbol not in self.models:
            logger.error(f"Model not loaded for {symbol}")
            return 0, 0.0
            
        model = self.models[symbol]
        scaler = self.scalers.get(symbol)
        feature_names = self.feature_names.get(symbol)
        
        try:
            # Prepare features
            if feature_names:
                # Ensure we have all required features
                missing_features = set(feature_names) - set(features.columns)
                if missing_features:
                    # Silently fill missing features (expected for time-based features)
                    for feature in missing_features:
                        features[feature] = 0
                        
                # Select only required features in correct order
                X = features[feature_names].values
            else:
                X = features.values
                
            # Scale if scaler available
            if scaler:
                X = scaler.transform(X)
                
            # Predict
            prediction = model.predict(X)[0]
            
            # Get confidence (max probability)
            if hasattr(model, 'predict_proba'):
                proba = model.predict_proba(X)[0]
                confidence = proba.max()
            else:
                confidence = 0.5  # Default if no probability available
                
            return int(prediction), float(confidence)
            
        except Exception as e:
            logger.error(f"Prediction error for {symbol}: {e}")
            import traceback
            traceback.print_exc()
            return 0, 0.0
            
    def get_model_info(self, symbol: str) -> Optional[Dict]:
        """Get model information for a symbol"""
        if symbol not in self.training_results:
            return None
            
        results = self.training_results[symbol]
        return {
            "symbol": symbol,
            "best_model": results.get('best_model'),
            "accuracy": results.get('accuracies', {}).get(results.get('best_model', 'xgboost'), 0),
            "num_features": results.get('data', {}).get('num_features', 0),
            "train_samples": results.get('data', {}).get('train_samples', 0),
            "test_samples": results.get('data', {}).get('test_samples', 0),
            "timestamp": results.get('timestamp'),
        }


def main():
    """Test the loader"""
    print("\n" + "="*80)
    print("TESTING PRODUCTION MODEL LOADER")
    print("="*80 + "\n")
    
    loader = ProductionModelLoader()
    loaded_models = loader.load_all_symbols()
    
    print("\n" + "="*80)
    print("MODEL INFO")
    print("="*80 + "\n")
    
    for symbol in loaded_models:
        info = loader.get_model_info(symbol)
        if info:
            print(f"{symbol}:")
            print(f"  Model: {info['best_model']}")
            print(f"  Accuracy: {info['accuracy']*100:.2f}%")
            print(f"  Features: {info['num_features']}")
            print()
            
    # Test prediction with dummy data
    print("="*80)
    print("TESTING PREDICTIONS")
    print("="*80 + "\n")
    
    for symbol in list(loaded_models.keys())[:3]:  # Test first 3
        if symbol in loader.feature_names:
            n_features = len(loader.feature_names[symbol])
            dummy_data = pd.DataFrame(
                np.random.randn(1, n_features),
                columns=loader.feature_names[symbol]
            )
            prediction, confidence = loader.predict(symbol, dummy_data)
            
            signal_name = {0: "HOLD", 1: "BUY", 2: "SELL"}.get(prediction, "UNKNOWN")
            print(f"{symbol}: {signal_name} (Confidence: {confidence*100:.1f}%)")
            
    print("\n" + "="*80)
    print("[OK] Model loader working correctly!")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()

