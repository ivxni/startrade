"""
Get Model Accuracies from trained models
"""

import os
import json
import pickle
from datetime import datetime


def get_model_accuracy(model_path):
    """Load model and extract test accuracy"""
    try:
        with open(model_path, 'rb') as f:
            model_data = pickle.load(f)
            
        # Models are saved as dict with 'model' and 'metrics'
        if isinstance(model_data, dict) and 'metrics' in model_data:
            return model_data['metrics'].get('test_accuracy', 0)
        else:
            return 0
    except Exception as e:
        print(f"Error loading {model_path}: {e}")
        return 0


def main():
    """Generate model_accuracies.json from trained models"""
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD', 'USDCAD', 'NZDUSD']
    accuracies = {}
    
    print("="*80)
    print("  EXTRACTING MODEL ACCURACIES")
    print("="*80)
    
    models_dir = 'models'
    
    for symbol in symbols:
        # Find latest V3 Ultimate model for this symbol
        model_files = [f for f in os.listdir(models_dir) 
                      if f.startswith(symbol) and 'ultimate_v3' in f.lower() and f.endswith('.pkl')]
        
        if not model_files:
            print(f"⚠️  {symbol}: No model found")
            accuracies[symbol] = {
                'test_accuracy': 0,
                'model_found': False,
                'last_updated': datetime.now().isoformat()
            }
            continue
        
        # Use latest model
        latest_model = sorted(model_files)[-1]
        model_path = os.path.join(models_dir, latest_model)
        
        # Extract accuracy
        accuracy = get_model_accuracy(model_path)
        
        accuracies[symbol] = {
            'test_accuracy': round(accuracy * 100, 1),  # Convert to percentage
            'model_file': latest_model,
            'model_found': True,
            'last_updated': datetime.now().isoformat()
        }
        
        print(f"✅ {symbol}: {accuracies[symbol]['test_accuracy']:.1f}% (from {latest_model})")
    
    # Save to JSON
    output_file = 'backend/data/model_accuracies.json'
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(accuracies, f, indent=2)
    
    print(f"\n💾 Saved to: {output_file}")
    print("="*80)
    print("✅ DONE! Backend can now serve these accuracies.")


if __name__ == "__main__":
    main()

