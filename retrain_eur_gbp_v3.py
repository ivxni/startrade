"""
RE-TRAIN EURUSD & GBPUSD WITH FIXED V3 FEATURES
Only retrain these 2 pairs, USDJPY is already perfect!
"""

import sys
sys.path.append('src')

from train_v3_ultimate import train_v3_model
from config_loader import ConfigLoader

def main():
    print("="*80)
    print("  RE-TRAINING EURUSD & GBPUSD WITH FIXED V3 FEATURES")
    print("="*80)
    print()
    print("  Fixes Applied:")
    print("  ✅ Multi-Asset Correlations (loading data first)")
    print("  ✅ Macro Features (fetching indicators first)")
    print("  ✅ News Sentiment (correct parameter order)")
    print()
    print("="*80)
    print()
    
    # Load config
    config_loader = ConfigLoader()
    config = config_loader.config
    
    symbols = ['EURUSD', 'GBPUSD']
    results = []
    
    for i, symbol in enumerate(symbols, 1):
        print(f"\n[{i}/2] Training {symbol}...")
        print("-" * 80)
        
        try:
            result = train_v3_model(symbol, config)
            if result:
                results.append(result)
                print(f"\n✅ {symbol} V3 training complete!")
                print(f"   Test Accuracy: {result['metrics']['test_accuracy']:.2%}")
                print(f"   Features: {result['num_features']}")
        except Exception as e:
            print(f"\n❌ {symbol} training failed: {e}")
            import traceback
            traceback.print_exc()
    
    # Summary
    print("\n" + "="*80)
    print("  RE-TRAINING SUMMARY")
    print("="*80)
    print()
    
    if results:
        for result in results:
            print(f"\n{result['symbol']}:")
            print(f"  Test Accuracy: {result['metrics']['test_accuracy']:.2%}")
            print(f"  Features: {result['num_features']}")
            print(f"  Model: {result['model_path']}")
        
        import numpy as np
        avg_acc = np.mean([r['metrics']['test_accuracy'] for r in results])
        
        print(f"\nAverage Accuracy: {avg_acc:.2%}")
        print("\n✅ RE-TRAINING COMPLETE!")
        print("\n📊 COMPARISON:")
        print("  Before: EUR 46%, GBP 48%")
        print(f"  After:  EUR {results[0]['metrics']['test_accuracy']:.0%}, GBP {results[1]['metrics']['test_accuracy']:.0%}")
    else:
        print("\n❌ No models trained!")

if __name__ == '__main__':
    main()

