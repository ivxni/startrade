import joblib

models = [
    'EURUSD_scalping_5m_20251105_142519.pkl',
    'GBPUSD_scalping_5m_20251105_142538.pkl',
    'USDCAD_scalping_5m_20251105_142545.pkl',
    'AUDUSD_scalping_5m_20251105_142605.pkl',
    'NZDUSD_scalping_5m_20251105_142611.pkl'
]

print("\n" + "="*80)
print("NEW MODELS PERFORMANCE")
print("="*80)

for model_file in models:
    symbol = model_file.split('_')[0]
    model_path = f'models/{model_file}'
    
    try:
        model = joblib.load(model_path)
        metrics = model.get('metrics', {})
        
        test_acc = metrics.get('test_accuracy', 0) * 100
        train_acc = metrics.get('train_accuracy', 0) * 100
        
        # Quality rating
        if test_acc >= 65:
            status = "[EXCELLENT]"
        elif test_acc >= 60:
            status = "[GOOD]"
        elif test_acc >= 55:
            status = "[MODERATE]"
        else:
            status = "[POOR]"
        
        print(f"\n{status} {symbol}")
        print(f"   Test Accuracy:  {test_acc:.1f}%")
        print(f"   Train Accuracy: {train_acc:.1f}%")
        
        # Show individual model performance
        for key, val in metrics.items():
            if 'accuracy' in key and key not in ['test_accuracy', 'train_accuracy']:
                print(f"   {key}: {val*100:.1f}%")
        
    except Exception as e:
        print(f"\n[ERROR] {symbol}: {e}")

print("\n" + "="*80 + "\n")

