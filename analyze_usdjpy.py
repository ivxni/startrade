"""
Analyze USDJPY to understand why accuracy is low
"""
import sys
import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import MetaTrader5 as mt5

script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(script_dir, 'src'))

print("\n" + "="*80)
print("USDJPY ANALYSIS - Why is accuracy low?")
print("="*80 + "\n")

# 1. Check data quality
data_dir = 'data'
data_files = [f for f in os.listdir(data_dir) if 'USDJPY' in f and '5m' in f.lower()]

if data_files:
    data_files.sort(key=lambda x: os.path.getsize(os.path.join(data_dir, x)), reverse=True)
    best_file = data_files[0]
    
    print(f"[1/4] Loading USDJPY data: {best_file}")
    df = pd.read_csv(os.path.join(data_dir, best_file))
    
    if 'time' in df.columns:
        df['time'] = pd.to_datetime(df['time'])
    elif 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.rename(columns={'timestamp': 'time'}, inplace=True)
    
    print(f"   Total bars: {len(df)}")
    print(f"   Date range: {df['time'].min()} to {df['time'].max()}")
    print(f"   Days of data: {(df['time'].max() - df['time'].min()).days}")
    
    # 2. Check volatility
    print(f"\n[2/4] Checking USDJPY volatility...")
    
    df['returns'] = df['close'].pct_change()
    df['abs_returns'] = df['returns'].abs()
    
    avg_return = df['abs_returns'].mean()
    std_return = df['returns'].std()
    
    print(f"   Average absolute return: {avg_return:.6f} ({avg_return*100:.4f}%)")
    print(f"   Standard deviation: {std_return:.6f}")
    
    # Compare with threshold
    threshold = 0.0002  # 2 pips
    print(f"\n   Threshold used: {threshold} ({threshold*100:.3f}%)")
    print(f"   Avg movement: {avg_return:.6f}")
    print(f"   Movement/Threshold ratio: {avg_return/threshold:.2f}x")
    
    if avg_return < threshold * 0.5:
        print(f"   WARNING: USDJPY moves less than half the threshold!")
        print(f"   Recommended threshold: {avg_return * 2:.6f} ({avg_return*2*100:.4f}%)")
    
    # 3. Check price structure
    print(f"\n[3/4] Checking USDJPY price structure...")
    
    # JPY pairs are quoted differently (around 150 instead of 1.10)
    avg_price = df['close'].mean()
    print(f"   Average price: {avg_price:.2f}")
    
    # Calculate what 0.0002 means in actual pips
    pip_value = avg_price * threshold
    print(f"   0.0002 threshold = {pip_value:.4f} JPY = ~{pip_value*100:.1f} pips")
    
    # For USDJPY, 1 pip = 0.01 JPY
    actual_pips = pip_value / 0.01
    print(f"   Actual pips: {actual_pips:.2f}")
    
    if actual_pips < 2:
        print(f"   WARNING: Threshold is only {actual_pips:.2f} pips!")
        print(f"   This is too small for USDJPY!")
        recommended = 0.01 / avg_price * 3  # 3 pips
        print(f"   Recommended threshold: {recommended:.6f} (3 pips)")
    
    # 4. Check 5-candle movement
    print(f"\n[4/4] Checking 5-candle future movement...")
    
    df['future_close'] = df['close'].shift(-5)
    df['future_return'] = (df['future_close'] / df['close']) - 1
    df['future_abs_return'] = df['future_return'].abs()
    
    avg_5candle = df['future_abs_return'].mean()
    print(f"   Average 5-candle movement: {avg_5candle:.6f} ({avg_5candle*100:.4f}%)")
    print(f"   Movement/Threshold ratio: {avg_5candle/threshold:.2f}x")
    
    # Check distribution with different thresholds
    print(f"\n" + "="*80)
    print("TESTING DIFFERENT THRESHOLDS")
    print("="*80 + "\n")
    
    test_thresholds = [
        0.0001,  # 1 pip
        0.00015, # 1.5 pips
        0.0002,  # 2 pips (current)
        0.00025, # 2.5 pips
        0.0003,  # 3 pips
        0.00035, # 3.5 pips
        0.0004,  # 4 pips
    ]
    
    print(f"{'Threshold':<12} {'Pips':<8} {'BUY%':<8} {'SELL%':<8} {'HOLD%':<8} {'Balance Score':<15}")
    print("-" * 80)
    
    best_threshold = None
    best_score = 0
    
    for th in test_thresholds:
        target = pd.Series(0, index=df.index)
        target[df['future_return'] > th] = 1   # BUY
        target[df['future_return'] < -th] = -1  # SELL
        
        buy_pct = (target == 1).sum() / len(target) * 100
        sell_pct = (target == -1).sum() / len(target) * 100
        hold_pct = (target == 0).sum() / len(target) * 100
        
        # Balance score: want 25-35% for each class
        # Penalize if HOLD > 50% or any class < 20%
        if hold_pct > 50:
            balance_score = 0
        elif buy_pct < 20 or sell_pct < 20:
            balance_score = 50
        else:
            # Perfect balance = all 33.3%
            balance_score = 100 - abs(buy_pct - 33.3) - abs(sell_pct - 33.3) - abs(hold_pct - 33.3)
        
        pips = th / 0.01 * avg_price
        status = ""
        if balance_score > best_score:
            best_score = balance_score
            best_threshold = th
            status = " <-- BEST"
        
        print(f"{th:<12.6f} {pips:<8.2f} {buy_pct:<8.1f} {sell_pct:<8.1f} {hold_pct:<8.1f} {balance_score:<15.1f}{status}")
    
    print("\n" + "="*80)
    print("RECOMMENDATION")
    print("="*80 + "\n")
    
    if best_threshold:
        pips = best_threshold / 0.01 * avg_price
        print(f"BEST THRESHOLD: {best_threshold:.6f} ({best_threshold*100:.4f}% = ~{pips:.1f} pips)")
        print(f"Balance Score: {best_score:.1f}/100")
        print(f"\nThis should give better accuracy while maintaining balance!")
    
    # 5. Additional recommendations
    print(f"\n" + "="*80)
    print("ADDITIONAL RECOMMENDATIONS")
    print("="*80 + "\n")
    
    print("1. THRESHOLD ADJUSTMENT:")
    print(f"   Current: 0.0002 (2 pips)")
    print(f"   Recommended: {best_threshold:.6f} (~{pips:.1f} pips)")
    print()
    
    print("2. MORE TRAINING DATA:")
    current_days = (df['time'].max() - df['time'].min()).days
    if current_days < 120:
        print(f"   Current: {current_days} days")
        print(f"   Recommended: 120+ days (4 months)")
        print(f"   USDJPY needs more data because JPY pairs are different!")
    else:
        print(f"   Current: {current_days} days - OK!")
    print()
    
    print("3. SPECIAL FEATURES FOR JPY:")
    print("   - JPY pairs react differently to news")
    print("   - Consider adding Japan-specific economic indicators")
    print("   - BOJ (Bank of Japan) announcements are critical")
    print()
    
    print("4. HYPERPARAMETER TUNING:")
    print("   - Try deeper trees (max_depth=12)")
    print("   - More estimators (n_estimators=500)")
    print("   - Different learning rate (0.01-0.03)")
    print()

else:
    print("ERROR: No USDJPY data found!")
    print("\nCollecting fresh data from MT5...")
    
    if not mt5.initialize():
        print("MT5 initialization failed!")
    else:
        to_date = datetime.now()
        from_date = to_date - timedelta(days=120)  # 4 months
        
        rates = mt5.copy_rates_range('USDJPY', mt5.TIMEFRAME_M5, from_date, to_date)
        mt5.shutdown()
        
        if rates is not None and len(rates) > 0:
            df = pd.DataFrame(rates)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            
            filename = f'USDJPY_5m_{from_date.strftime("%Y%m%d")}_{to_date.strftime("%Y%m%d")}.csv'
            df.to_csv(os.path.join(data_dir, filename), index=False)
            
            print(f"Saved {len(df)} bars to {filename}")
            print("Rerun this script to analyze!")
        else:
            print("Failed to collect USDJPY data from MT5")

print("\n" + "="*80 + "\n")

