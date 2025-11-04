"""
Quick script to check the new adaptive models
"""
import joblib
import os
from datetime import datetime

models_dir = 'models'

# New adaptive models
adaptive_models = [
    'EURUSD_v3_adaptive_20251104_190037.pkl',
    'GBPUSD_v3_adaptive_20251104_190330.pkl',
    'USDJPY_v3_adaptive_20251104_190625.pkl',
    'AUDUSD_v3_adaptive_20251104_190942.pkl',
    'USDCAD_v3_adaptive_20251104_191026.pkl',
]

print("\n" + "="*80)
print("ADAPTIVE MODEL ANALYSIS")
print("="*80 + "\n")

results = []

for model_file in adaptive_models:
    model_path = os.path.join(models_dir, model_file)
    
    if not os.path.exists(model_path):
        print(f"❌ {model_file} - NOT FOUND")
        continue
    
    try:
        model_dict = joblib.load(model_path)
        
        symbol = model_dict.get('symbol', 'UNKNOWN')
        accuracy = model_dict.get('accuracies', {}).get('xgboost', 0)
        threshold = model_dict.get('threshold', 0)
        distribution = model_dict.get('distribution', {})
        
        buy_pct = distribution.get('buy', 0)
        sell_pct = distribution.get('sell', 0)
        hold_pct = distribution.get('hold', 0)
        
        results.append({
            'symbol': symbol,
            'accuracy': accuracy,
            'threshold': threshold,
            'buy': buy_pct,
            'sell': sell_pct,
            'hold': hold_pct
        })
        
        print(f"{'='*80}")
        print(f"[{symbol}]")
        print(f"{'='*80}")
        print(f"   Accuracy: {accuracy:.2f}%")
        print(f"   Threshold: {threshold} ({threshold*100:.3f}%)")
        print(f"   Distribution:")
        print(f"      BUY:  {buy_pct:5.1f}%")
        print(f"      SELL: {sell_pct:5.1f}%")
        print(f"      HOLD: {hold_pct:5.1f}%")
        
        # Analysis
        if hold_pct > 60:
            status = "WARNING: STILL TOO MUCH HOLD!"
        elif hold_pct < 30:
            status = "WARNING: TOO LITTLE HOLD!"
        else:
            status = "OK: GOOD DISTRIBUTION!"
        
        if accuracy < 35:
            acc_status = "BAD: VERY LOW ACCURACY!"
        elif accuracy < 45:
            acc_status = "WARNING: LOW ACCURACY"
        elif accuracy > 80:
            acc_status = "WARNING: TOO HIGH (might be overfitting or broken)"
        else:
            acc_status = "OK: GOOD ACCURACY"
        
        print(f"\n   Distribution: {status}")
        print(f"   Accuracy: {acc_status}\n")
        
    except Exception as e:
        print(f"❌ ERROR loading {model_file}: {str(e)}\n")

# Summary table
print("\n" + "="*80)
print("SUMMARY TABLE")
print("="*80 + "\n")

print(f"{'Symbol':<10} {'Accuracy':<12} {'BUY%':<8} {'SELL%':<8} {'HOLD%':<8} {'Status':<20}")
print("-" * 80)

for r in results:
    symbol = r['symbol']
    acc = r['accuracy']
    buy = r['buy']
    sell = r['sell']
    hold = r['hold']
    
    # Status
    if hold > 60:
        status = "X Too much HOLD"
    elif hold < 30:
        status = "! Too little HOLD"
    elif acc < 35:
        status = "X Accuracy too low"
    elif acc > 80:
        status = "! Accuracy too high"
    else:
        status = "OK GOOD!"
    
    print(f"{symbol:<10} {acc:>6.2f}%      {buy:>5.1f}%   {sell:>5.1f}%   {hold:>5.1f}%   {status}")

print("\n" + "="*80)
print("RECOMMENDATIONS")
print("="*80 + "\n")

good_models = [r for r in results if 30 <= r['hold'] <= 60 and 35 <= r['accuracy'] <= 80]
warning_models = [r for r in results if r['hold'] > 60 or r['accuracy'] > 80]
bad_models = [r for r in results if r['accuracy'] < 35]

if good_models:
    print("OK - USABLE MODELS:")
    for r in good_models:
        print(f"   - {r['symbol']} ({r['accuracy']:.1f}% accuracy)")
    print()

if warning_models:
    print("WARNING - MODELS WITH ISSUES:")
    for r in warning_models:
        reason = "High HOLD%" if r['hold'] > 60 else "High Accuracy (overfitting?)"
        print(f"   - {r['symbol']} ({reason})")
    print()

if bad_models:
    print("BAD - DO NOT USE:")
    for r in bad_models:
        print(f"   - {r['symbol']} (Accuracy too low: {r['accuracy']:.1f}%)")
    print()

# Add comparison with fast models
print("\n" + "="*80)
print("COMPARISON: ADAPTIVE vs FAST vs OLD")
print("="*80 + "\n")

print("Using these models is RECOMMENDED:")
print()

# XAUUSD & NZDUSD - use FAST (they were already good)
print("OK - XAUUSD: Use XAUUSD_v3_fast_20251104_183212.pkl")
print("OK - NZDUSD: Use NZDUSD_v3_fast_20251104_182833.pkl")
print()

# Others - use ADAPTIVE
for r in results:
    symbol = r['symbol']
    if 30 <= r['hold'] <= 60 and 35 <= r['accuracy'] <= 80:
        print(f"OK - {symbol}: Use {symbol}_v3_adaptive_* (NEW)")
    elif r['hold'] > 60:
        print(f"WARNING - {symbol}: Still has HOLD problem - might need EVEN SMALLER threshold")
    elif r['accuracy'] < 35:
        print(f"BAD - {symbol}: Accuracy too low - DO NOT USE")
    else:
        print(f"WARNING - {symbol}: Check manually")

print("\n" + "="*80 + "\n")

