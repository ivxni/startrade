"""
Analyze all ML models and their performance
"""
import os
import joblib
import glob
from pathlib import Path

def analyze_model(model_path):
    """Analyze a single model file"""
    try:
        model_data = joblib.load(model_path)
        
        # Extract info
        symbol = os.path.basename(model_path).split('_')[0]
        
        # Get model metrics
        metrics = model_data.get('metrics', {})
        accuracy = metrics.get('accuracy', 0.0)
        precision = metrics.get('precision', {})
        recall = metrics.get('recall', {})
        f1 = metrics.get('f1_score', {})
        
        # Get class distribution
        train_dist = model_data.get('train_distribution', {})
        
        # Get feature count
        feature_columns = model_data.get('feature_columns', [])
        n_features = len(feature_columns)
        
        return {
            'symbol': symbol,
            'file': os.path.basename(model_path),
            'accuracy': accuracy * 100,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'n_features': n_features,
            'train_dist': train_dist,
            'created': model_data.get('created_at', 'Unknown')
        }
    except Exception as e:
        return {
            'symbol': '???',
            'file': os.path.basename(model_path),
            'error': str(e)
        }

def main():
    models_dir = 'models/'
    
    # Find all scalping models
    model_files = glob.glob(os.path.join(models_dir, '*scalping_5m*.pkl'))
    
    print("\n" + "="*80)
    print("MODEL PERFORMANCE ANALYSIS")
    print("="*80)
    
    # Group by symbol (use latest model per symbol)
    symbol_models = {}
    for model_path in model_files:
        info = analyze_model(model_path)
        
        if 'error' in info:
            print(f"\n[ERROR] {info['file']}: {info['error']}")
            continue
        
        symbol = info['symbol']
        
        # Keep only the latest model per symbol (highest accuracy or newest)
        if symbol not in symbol_models or info['accuracy'] > symbol_models[symbol]['accuracy']:
            symbol_models[symbol] = info
    
    # Display results sorted by symbol
    symbols_sorted = sorted(symbol_models.keys())
    
    for symbol in symbols_sorted:
        info = symbol_models[symbol]
        
        acc = info['accuracy']
        prec = info['precision']
        rec = info['recall']
        
        # Determine quality rating
        if acc >= 65:
            quality = "[EXCELLENT]"
            emoji = "[OK]"
        elif acc >= 60:
            quality = "[GOOD]"
            emoji = "[+]"
        elif acc >= 55:
            quality = "[MODERATE]"
            emoji = "[!]"
        else:
            quality = "[POOR]"
            emoji = "[X]"
        
        print(f"\n{emoji} {symbol} {quality}")
        print(f"   File: {info['file']}")
        print(f"   Overall Accuracy: {acc:.1f}%")
        print(f"   Features: {info['n_features']}")
        
        # Class-specific metrics
        if prec:
            print(f"   Precision: SELL={prec.get('0', 0)*100:.1f}% | HOLD={prec.get('1', 0)*100:.1f}% | BUY={prec.get('2', 0)*100:.1f}%")
        if rec:
            print(f"   Recall:    SELL={rec.get('0', 0)*100:.1f}% | HOLD={rec.get('1', 0)*100:.1f}% | BUY={rec.get('2', 0)*100:.1f}%")
        
        # Training distribution
        if info['train_dist']:
            total = sum(info['train_dist'].values())
            print(f"   Training Data: {total} samples")
            for cls, count in sorted(info['train_dist'].items()):
                pct = (count / total * 100) if total > 0 else 0
                cls_name = {0: 'SELL', 1: 'HOLD', 2: 'BUY'}.get(int(cls), cls)
                print(f"      {cls_name}: {count} ({pct:.1f}%)")
    
    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)
    
    excellent = sum(1 for i in symbol_models.values() if i['accuracy'] >= 65)
    good = sum(1 for i in symbol_models.values() if 60 <= i['accuracy'] < 65)
    moderate = sum(1 for i in symbol_models.values() if 55 <= i['accuracy'] < 60)
    poor = sum(1 for i in symbol_models.values() if i['accuracy'] < 55)
    
    avg_acc = sum(i['accuracy'] for i in symbol_models.values()) / len(symbol_models) if symbol_models else 0
    
    print(f"Total Models: {len(symbol_models)}")
    print(f"Average Accuracy: {avg_acc:.1f}%")
    print(f"\n[OK] Excellent (65%+): {excellent}")
    print(f"[GOOD] Good (60-65%): {good}")
    print(f"[WARN] Moderate (55-60%): {moderate}")
    print(f"[POOR] Poor (<55%): {poor}")
    
    # Recommendations
    print("\n" + "="*80)
    print("RECOMMENDATIONS")
    print("="*80)
    
    poor_symbols = [s for s, i in symbol_models.items() if i['accuracy'] < 55]
    if poor_symbols:
        print(f"\n[X] DISABLE these symbols (poor performance):")
        for s in poor_symbols:
            print(f"   - {s} ({symbol_models[s]['accuracy']:.1f}%)")
    
    good_symbols = [s for s, i in symbol_models.items() if i['accuracy'] >= 60]
    if good_symbols:
        print(f"\n[OK] KEEP these symbols (good performance):")
        for s in good_symbols:
            print(f"   - {s} ({symbol_models[s]['accuracy']:.1f}%)")
    
    print("\n" + "="*80 + "\n")

if __name__ == '__main__':
    main()

