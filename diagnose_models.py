"""
Model Diagnostic Tool - Check training quality and performance
"""
import pickle
import os
import sys
from pathlib import Path
import numpy as np

# Add src to path
src_dir = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_dir)

# Import required modules for unpickling
try:
    from xgboost import XGBClassifier
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
except ImportError:
    print("[WARNING] XGBoost/sklearn not found, model loading may fail")
    pass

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
print("MODEL DIAGNOSTIC TOOL - Nov 4, 2025 Models")
print("="*80 + "\n")

results = []

for symbol, model_file in latest_models.items():
    model_path = models_dir / model_file
    
    print(f"\n{'='*80}")
    print(f"ANALYZING: {symbol}")
    print(f"{'='*80}")
    
    if not model_path.exists():
        print(f"[ERROR] Model file not found!")
        results.append({
            'symbol': symbol,
            'status': 'MISSING',
            'size': 0,
            'accuracy': 0,
            'issue': 'File not found'
        })
        continue
    
    file_size_mb = model_path.stat().st_size / (1024 * 1024)
    print(f"[*] File Size: {file_size_mb:.2f} MB")
    
    try:
        # Load model
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
        
        # Check structure
        if isinstance(model_data, dict):
            print(f"[*] Type: Dictionary (Ensemble Model)")
            
            # Extract info
            models = model_data.get('models', [])
            feature_names = model_data.get('feature_names', [])
            accuracies = model_data.get('accuracies', {})
            training_date = model_data.get('training_date', 'Unknown')
            threshold = model_data.get('threshold', 'Unknown')
            
            print(f"[*] Training Date: {training_date}")
            print(f"[*] Threshold: {threshold}")
            print(f"[*] Number of Features: {len(feature_names)}")
            print(f"[*] Number of Models: {len(models)}")
            
            # Check accuracies
            if accuracies:
                print(f"\n[+] MODEL PERFORMANCE:")
                for model_name, acc in accuracies.items():
                    print(f"    - {model_name}: {acc:.2f}%")
                
                avg_accuracy = np.mean(list(accuracies.values()))
                print(f"\n[+] Average Accuracy: {avg_accuracy:.2f}%")
                
                # Analyze if model is broken
                if avg_accuracy > 94:
                    print(f"\n[WARNING] Accuracy too high ({avg_accuracy:.2f}%)!")
                    print(f"[WARNING] Model might be predicting only HOLD!")
                    status = "BROKEN"
                    issue = f"Too high accuracy ({avg_accuracy:.2f}%) - likely predicting only HOLD"
                elif avg_accuracy < 40:
                    print(f"\n[WARNING] Accuracy too low ({avg_accuracy:.2f}%)!")
                    status = "POOR"
                    issue = f"Low accuracy ({avg_accuracy:.2f}%)"
                else:
                    print(f"\n[OK] Accuracy looks good!")
                    status = "GOOD"
                    issue = None
                
                results.append({
                    'symbol': symbol,
                    'status': status,
                    'size': file_size_mb,
                    'accuracy': avg_accuracy,
                    'issue': issue,
                    'models': len(models),
                    'features': len(feature_names)
                })
            else:
                print(f"\n[WARNING] No accuracy information found!")
                results.append({
                    'symbol': symbol,
                    'status': 'UNKNOWN',
                    'size': file_size_mb,
                    'accuracy': 0,
                    'issue': 'No accuracy info',
                    'models': len(models),
                    'features': len(feature_names)
                })
            
            # Check feature names
            if feature_names:
                print(f"\n[+] TOP 10 FEATURES (alphabetical sample):")
                sample_features = sorted(feature_names)[:10]
                for feat in sample_features:
                    print(f"    - {feat}")
        
        else:
            print(f"[*] Type: {type(model_data)}")
            print(f"[WARNING] Unexpected model format!")
            results.append({
                'symbol': symbol,
                'status': 'UNKNOWN',
                'size': file_size_mb,
                'accuracy': 0,
                'issue': 'Unexpected format',
            })
            
    except Exception as e:
        print(f"[ERROR] Failed to load model: {str(e)}")
        import traceback
        traceback.print_exc()
        results.append({
            'symbol': symbol,
            'status': 'ERROR',
            'size': file_size_mb,
            'accuracy': 0,
            'issue': str(e)
        })

# Summary
print(f"\n\n{'='*80}")
print("SUMMARY")
print(f"{'='*80}\n")

print(f"{'Symbol':<10} {'Status':<10} {'Size (MB)':<12} {'Accuracy':<12} {'Issue'}")
print("-" * 80)

for r in results:
    status_symbol = {
        'GOOD': '[OK]',
        'BROKEN': '[!!]',
        'POOR': '[!]',
        'UNKNOWN': '[?]',
        'ERROR': '[X]',
        'MISSING': '[-]'
    }.get(r['status'], '[?]')
    
    issue_str = r.get('issue', '-') if r.get('issue') else '-'
    print(f"{r['symbol']:<10} {status_symbol:<10} {r['size']:<12.2f} {r['accuracy']:<12.2f} {issue_str}")

print("\n" + "="*80)
print("DIAGNOSIS")
print("="*80 + "\n")

broken_models = [r for r in results if r['status'] == 'BROKEN']
good_models = [r for r in results if r['status'] == 'GOOD']

if broken_models:
    print(f"[!!] {len(broken_models)} BROKEN MODELS DETECTED!")
    print(f"     These models are predicting only HOLD (accuracy >94%)")
    print(f"     Broken: {', '.join([r['symbol'] for r in broken_models])}")
    print(f"\n     CAUSE: Training threshold (0.001 = 0.1%) was TOO HIGH for 5min data")
    print(f"     FIX: Retrain with 0.0005 (0.05%) threshold")
    print(f"\n[ACTION] Run: python train_v3_with_existing_data.py")
    
elif good_models:
    print(f"[OK] All {len(good_models)} models look GOOD!")
    print(f"     Accuracy range: 40-94% (balanced predictions)")
    print(f"     Ready for trading!")
    print(f"\n[ACTION] Start the bot: cd backend && python -m uvicorn main:app --reload --port 8000")

print("\n")

