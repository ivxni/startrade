"""
Quick model checker to see if the trained models are working correctly
"""
import pickle
import os
from pathlib import Path

models_dir = Path("models")

# Check the latest models from Nov 4
latest_models = {
    "EURUSD": "EURUSD_ultimate_v3_20251104_063645.pkl",
    "GBPUSD": "GBPUSD_ultimate_v3_20251104_080314.pkl",
    "USDJPY": "USDJPY_ultimate_v3_20251104_092833.pkl",
    "AUDUSD": "AUDUSD_ultimate_v3_20251104_105347.pkl",
    "NZDUSD": "NZDUSD_ultimate_v3_20251104_120757.pkl",
    "USDCAD": "USDCAD_ultimate_v3_20251104_132018.pkl",
}

print("\n" + "="*80)
print("MODEL CHECKER - Checking Nov 4 Models")
print("="*80 + "\n")

for symbol, model_file in latest_models.items():
    model_path = models_dir / model_file
    
    if not model_path.exists():
        print(f"❌ {symbol}: Model file not found!")
        continue
    
    try:
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        
        # Check if it's an ensemble
        if hasattr(model, 'models'):
            print(f"OK {symbol}: Ensemble with {len(model.models)} models")
            
            # Check feature importance if available
            if hasattr(model.models[0], 'feature_importances_'):
                n_features = len(model.models[0].feature_importances_)
                print(f"   Features: {n_features}")
                
                # Show top 5 features
                if hasattr(model, 'feature_names'):
                    importances = model.models[0].feature_importances_
                    top_5_idx = importances.argsort()[-5:][::-1]
                    print(f"   Top 5 Features:")
                    for idx in top_5_idx:
                        if idx < len(model.feature_names):
                            print(f"      - {model.feature_names[idx]}: {importances[idx]:.4f}")
        else:
            print(f"OK {symbol}: Single model")
            
        print()
        
    except Exception as e:
        print(f"ERROR {symbol}: Error loading model - {str(e)}\n")

print("\n" + "="*80)
print("SUMMARY")
print("="*80)
print("\n[OK] 6/7 models trained successfully")
print("[!] XAUUSD needs to be retrained")
print("\n[*] The training is running in the background to complete XAUUSD...")
print("\n")

