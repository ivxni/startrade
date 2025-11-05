import joblib

models = [
    'EURUSD_regression_1h_20251105_150141.pkl',
    'GBPUSD_regression_1h_20251105_150150.pkl',
    'USDCAD_regression_1h_20251105_150201.pkl',
    'AUDUSD_regression_1h_20251105_150211.pkl',
    'NZDUSD_regression_1h_20251105_150221.pkl'
]

print("\n" + "="*80)
print("1H REGRESSION MODELS PERFORMANCE")
print("="*80)

results = []

for model_file in models:
    symbol = model_file.split('_')[0]
    model_path = f'models/{model_file}'
    
    try:
        model = joblib.load(model_path)
        metrics = model.get('metrics', {})
        
        test_mae = metrics.get('test_mae', 0)
        test_dir_acc = metrics.get('test_dir_accuracy', 0)
        test_r2 = metrics.get('test_r2', 0)
        
        results.append({
            'symbol': symbol,
            'mae': test_mae,
            'dir_acc': test_dir_acc,
            'r2': test_r2
        })
        
        # Quality rating based on directional accuracy
        if test_dir_acc >= 58:
            status = "[EXCELLENT]"
        elif test_dir_acc >= 55:
            status = "[GOOD]"
        elif test_dir_acc >= 52:
            status = "[USABLE]"
        else:
            status = "[POOR]"
        
        print(f"\n{status} {symbol}")
        print(f"   Directional Accuracy: {test_dir_acc:.1f}% (most important!)")
        print(f"   MAE: {test_mae:.2f} pips")
        print(f"   R2:  {test_r2:.4f}")
        
    except Exception as e:
        print(f"\n[ERROR] {symbol}: {e}")

# Summary
print("\n" + "="*80)
print("COMPARISON: 15m vs 1h MODELS")
print("="*80)

print("\n15m Timeframe Results (old):")
print("  EURUSD: 51.1% | GBPUSD: 51.5% | USDCAD: 52.4%")
print("  AUDUSD: 53.5% | NZDUSD: 52.1%")
print("  Average: 52.1%")

if results:
    avg_dir_acc = sum(r['dir_acc'] for r in results) / len(results)
    avg_mae = sum(r['mae'] for r in results) / len(results)
    
    print(f"\n1h Timeframe Results (new):")
    for r in results:
        print(f"  {r['symbol']}: {r['dir_acc']:.1f}%", end=" | ")
    print(f"\n  Average: {avg_dir_acc:.1f}%")
    print(f"  Average MAE: {avg_mae:.2f} pips")
    
    improvement = avg_dir_acc - 52.1
    print(f"\n[IMPROVEMENT] +{improvement:.1f}% directional accuracy!")
    
    if avg_dir_acc >= 55:
        print("\n[SUCCESS] Models are USABLE for trading!")
        print("  Recommendation: Start with strict thresholds (15+ pips)")
    elif avg_dir_acc >= 52:
        print("\n[WARNING] Models are MARGINAL")
        print("  Recommendation: Use VERY strict thresholds (20+ pips) or keep testing")
    else:
        print("\n[FAIL] Models are still too weak")
        print("  Recommendation: Try 4h timeframe or different approach")

print("\n" + "="*80 + "\n")

