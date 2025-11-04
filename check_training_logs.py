"""
Check training output to see if models were trained correctly
"""
import re
from pathlib import Path

# We'll parse the terminal output you showed me
terminal_output = """
================================================================================
TRAINING EURUSD
================================================================================
              precision    recall  f1-score   support

        SELL       0.00      0.00      0.00       172
        HOLD       0.95      1.00      0.98      6948
         BUY       0.00      0.00      0.00       156

    accuracy                           0.95      7276
   macro avg       0.32      0.33      0.33      7276
weighted avg       0.91      0.95      0.93      7276

EURUSD DONE! Accuracy: 95.49%

================================================================================
TRAINING GBPUSD
================================================================================
              precision    recall  f1-score   support

        SELL       0.00      0.00      0.00       282
        HOLD       0.93      1.00      0.97      6780
         BUY       0.00      0.00      0.00       205

    accuracy                           0.93      7267
   macro avg       0.31      0.33      0.32      7267
weighted avg       0.87      0.93      0.90      7267

GBPUSD DONE! Accuracy: 93.30%

================================================================================
TRAINING USDJPY
================================================================================
              precision    recall  f1-score   support

        SELL       0.00      0.00      0.00       341
        HOLD       0.90      1.00      0.95      6546
         BUY       0.00      0.00      0.00       371

    accuracy                           0.90      7258
   macro avg       0.30      0.33      0.32      7258
weighted avg       0.81      0.90      0.86      7258

USDJPY DONE! Accuracy: 90.19%
"""

print("\n" + "="*80)
print("TRAINING LOG ANALYSIS")
print("="*80 + "\n")

# Parse the output
pattern = r"TRAINING (\w+).*?precision.*?SELL\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+).*?HOLD\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+).*?BUY\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+).*?Accuracy:\s+(\d+\.\d+)%"

matches = re.findall(pattern, terminal_output, re.DOTALL)

print(f"{'Symbol':<10} {'Accuracy':<12} {'SELL Support':<15} {'HOLD Support':<15} {'BUY Support':<15} {'Status'}")
print("-" * 90)

for match in matches:
    symbol = match[0]
    sell_support = int(match[4])
    hold_support = int(match[8])
    buy_support = int(match[12])
    accuracy = float(match[13])
    
    total = sell_support + hold_support + buy_support
    sell_pct = (sell_support / total) * 100
    hold_pct = (hold_support / total) * 100
    buy_pct = (buy_support / total) * 100
    
    # Determine status
    if hold_pct > 90 and sell_pct < 5 and buy_pct < 5:
        status = "[!!] BROKEN"
    elif accuracy > 94:
        status = "[!] SUSPICIOUS"
    else:
        status = "[OK]"
    
    print(f"{symbol:<10} {accuracy:<12.2f} {sell_support} ({sell_pct:.1f}%){'':<5} {hold_support} ({hold_pct:.1f}%){'':<5} {buy_support} ({buy_pct:.1f}%){'':<5} {status}")

print("\n" + "="*80)
print("DIAGNOSIS")
print("="*80 + "\n")

print("[!!] CRITICAL ISSUE DETECTED!")
print()
print("Problem: ALL models are predicting ONLY HOLD!")
print("  - EURUSD: 96% HOLD (172 SELL, 6948 HOLD, 156 BUY)")
print("  - GBPUSD: 93% HOLD (282 SELL, 6780 HOLD, 205 BUY)")  
print("  - USDJPY: 90% HOLD (341 SELL, 6546 HOLD, 371 BUY)")
print()
print("Root Cause:")
print("  - Threshold 0.001 (0.1% = 10 pips) is TOO HIGH for M5 data")
print("  - Most M5 candles don't move 10 pips in 5 periods (25 min)")
print("  - Result: 90-96% of data labeled as HOLD")
print("  - Models learn to ALWAYS predict HOLD (easy 90%+ accuracy)")
print()
print("Evidence:")
print("  - SELL precision: 0.00 (never predicted)")
print("  - HOLD recall: 1.00 (always predicted)")
print("  - BUY precision: 0.00 (never predicted)")
print()
print("Fix Applied:")
print("  - Changed threshold from 0.001 (0.1%) to 0.0005 (0.05%)")
print("  - This means: 5 pips instead of 10 pips")
print("  - Expected distribution: ~15% BUY, ~15% SELL, ~70% HOLD")
print()
print("Action Required:")
print("  [1] RETRAIN all models with new 0.0005 threshold")
print("  [2] Training time: 2-3 hours")
print("  [3] Command: python train_v3_with_existing_data.py")
print()
print("="*80 + "\n")

