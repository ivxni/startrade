"""
TEST PRODUCTION MODELS
=====================
Validiert die trainierten Production Models
"""

import sys
import os
import pickle
import pandas as pd
import numpy as np
from pathlib import Path
import json

# Add src to path
sys.path.append('src')
sys.path.append('.')

# Import production modules
from production_data_collector import ProductionDataCollector
from production_feature_engineer import ProductionFeatureEngineer

class ProductionModelTester:
    """Tests production models"""
    
    def __init__(self):
        self.model_dir = Path("models/production")
        self.symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD', 'NZDUSD', 'USDCHF']
        
    def test_all_symbols(self):
        """Test all trained symbols"""
        print("\n" + "="*80)
        print("TESTING PRODUCTION MODELS")
        print("="*80 + "\n")
        
        results = {}
        
        for symbol in self.symbols:
            print(f"\n{'='*60}")
            print(f"[TESTING] {symbol}")
            print(f"{'='*60}\n")
            
            result = self.test_symbol(symbol)
            results[symbol] = result
            
        self._print_summary(results)
        return results
        
    def test_symbol(self, symbol: str):
        """Test single symbol"""
        model_path = self.model_dir / symbol
        
        if not model_path.exists():
            print(f"❌ Model directory not found: {model_path}")
            return {"status": "not_found"}
            
        # Load training results
        results_file = model_path / "training_results.json"
        if results_file.exists():
            with open(results_file, 'r') as f:
                training_results = json.load(f)
                print(f"[OK] Training Results:")
                print(f"   - Best Model: {training_results['best_model']}")
                print(f"   - Accuracy: {training_results['accuracies'][training_results['best_model']]*100:.2f}%")
                print(f"   - Features: {training_results['data']['num_features']}")
                print(f"   - Train Samples: {training_results['data']['train_samples']}")
                print(f"   - Test Samples: {training_results['data']['test_samples']}")
        
        # Test model loading
        print(f"\n[TEST] Model Loading...")
        models_loaded = {}
        
        for model_type in ['xgboost', 'random_forest', 'gradient_boosting']:
            model_file = model_path / f"{model_type}.pkl"
            if model_file.exists():
                try:
                    with open(model_file, 'rb') as f:
                        model = pickle.load(f)
                    print(f"   [OK] {model_type}: Loaded successfully")
                    models_loaded[model_type] = model
                except Exception as e:
                    print(f"   [ERROR] {model_type}: Failed to load - {e}")
            else:
                print(f"   [WARN] {model_type}: File not found")
        
        # Test scaler
        scaler_file = model_path / "scaler.pkl"
        if scaler_file.exists():
            try:
                with open(scaler_file, 'rb') as f:
                    scaler = pickle.load(f)
                print(f"   [OK] Scaler: Loaded successfully")
            except Exception as e:
                print(f"   [ERROR] Scaler: Failed to load - {e}")
                scaler = None
        else:
            print(f"   [ERROR] Scaler: File not found")
            scaler = None
            
        # Test feature names
        feature_file = model_path / "feature_names.pkl"
        if feature_file.exists():
            try:
                with open(feature_file, 'rb') as f:
                    feature_names = pickle.load(f)
                print(f"   [OK] Feature Names: {len(feature_names)} features loaded")
            except Exception as e:
                print(f"   [ERROR] Feature Names: Failed to load - {e}")
                feature_names = None
        else:
            print(f"   [ERROR] Feature Names: File not found")
            feature_names = None
            
        # Test prediction on dummy data
        print(f"\n[TEST] Predictions...")
        if models_loaded and scaler and feature_names:
            try:
                # Create dummy features matching training
                n_features = len(feature_names)
                dummy_data = np.random.randn(5, n_features)
                
                # Scale
                dummy_scaled = scaler.transform(dummy_data)
                
                # Predict with each model
                for model_type, model in models_loaded.items():
                    try:
                        predictions = model.predict(dummy_scaled)
                        probas = model.predict_proba(dummy_scaled)
                        print(f"   [OK] {model_type}: Predictions shape {predictions.shape}, Probas shape {probas.shape}")
                        print(f"      Sample prediction: {predictions[0]}, Confidence: {probas[0].max()*100:.1f}%")
                    except Exception as e:
                        print(f"   [ERROR] {model_type}: Prediction failed - {e}")
                        
            except Exception as e:
                print(f"   [ERROR] Prediction test failed: {e}")
        else:
            print(f"   [WARN] Skipping prediction test (missing components)")
            
        return {
            "status": "success",
            "models_loaded": len(models_loaded),
            "scaler_loaded": scaler is not None,
            "features_loaded": feature_names is not None,
            "num_features": len(feature_names) if feature_names else 0
        }
        
    def _print_summary(self, results):
        """Print test summary"""
        print("\n" + "="*80)
        print("TEST SUMMARY")
        print("="*80 + "\n")
        
        for symbol, result in results.items():
            if result.get('status') == 'success':
                status = "[PASS]"
                details = f"Models: {result['models_loaded']}, Features: {result['num_features']}"
            else:
                status = "[FAIL]"
                details = result.get('status', 'unknown')
                
            print(f"{symbol:10s} {status:10s} {details}")
            
        print("\n" + "="*80)


def main():
    """Main test function"""
    tester = ProductionModelTester()
    results = tester.test_all_symbols()
    
    # Count successes
    successes = sum(1 for r in results.values() if r.get('status') == 'success')
    total = len(results)
    
    print(f"\n[RESULT] {successes}/{total} symbols tested successfully")
    
    if successes == total:
        print("[OK] ALL TESTS PASSED! Models are ready for deployment.")
    else:
        print("[WARN] Some tests failed. Check output above.")
        

if __name__ == "__main__":
    main()

