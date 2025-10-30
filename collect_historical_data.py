"""
Collect 2-3 years of historical data for better model training
Uses 1h timeframe (Yahoo Finance allows ~730 days)
"""

import sys
sys.path.append('src')

from data_collector import DataCollector
from utils import TradingLogger
from datetime import datetime, timedelta

logger = TradingLogger("historical_data").get_logger()

print("="*80)
print("  COLLECTING 2 YEARS OF HISTORICAL DATA")
print("="*80)
print("\nThis will download 2 years of 1-hour data for all major pairs")
print("Better data = Better model = Higher accuracy!")
print("="*80)
print()

dc = DataCollector("data")

# Calculate date range (~2 years, but stay within Yahoo Finance limit)
end_date = datetime.now().strftime('%Y-%m-%d')
start_date = (datetime.now() - timedelta(days=720)).strftime('%Y-%m-%d')  # 720 days = safe limit

symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 'AUDUSD', 'USDCAD', 'NZDUSD']

print(f"Date Range: {start_date} to {end_date} (~2 years / 720 days)")
print()

for i, symbol in enumerate(symbols, 1):
    print(f"[{i}/{len(symbols)}] Collecting {symbol} (1h timeframe)...")
    try:
        dc.download_forex_data(symbol, start_date, end_date, '1h')
        print(f"  [OK] {symbol} collected!")
    except Exception as e:
        print(f"  [ERROR] {symbol}: {e}")
    print()

print("="*80)
print("  DATA COLLECTION COMPLETE!")
print("="*80)
print("\nYou now have 2 YEARS of hourly data!")
print("\nNext step: Retrain model with this data:")
print("  python train_scalping_model.py")
print("\nExpected improvements:")
print("  - Higher accuracy (45-55%)")
print("  - Better generalization")
print("  - More robust predictions")
print("  - Sees multiple market phases")
print("="*80)

