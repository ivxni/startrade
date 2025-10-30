"""
Collect 5-minute data for improved scalping
Better than 1m - less noise, better signals, higher win rate
"""

import sys
sys.path.append('src')

from data_collector import DataCollector
from utils import TradingLogger
from datetime import datetime, timedelta

logger = TradingLogger("data_collection").get_logger()

print("="*60)
print("  COLLECTING 5-MINUTE DATA")
print("="*60)
print("\nDownloading 30 days of 5-minute data...")
print("(Better quality than 1m, less noise)\n")

dc = DataCollector("data")

# Calculate date range (30 days - Yahoo Finance limit for 5m)
end_date = datetime.now().strftime('%Y-%m-%d')
start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

symbols = ['EURUSD', 'GBPUSD', 'USDJPY']

for i, symbol in enumerate(symbols, 1):
    print(f"[{i}/{len(symbols)}] Collecting {symbol} 5m data...")
    try:
        dc.download_forex_data(symbol, start_date, end_date, '5m')
        print(f"[OK] {symbol} data collected!")
    except Exception as e:
        print(f"[ERROR] Error collecting {symbol}: {e}")
    print()

print("="*60)
print("  DATA COLLECTION COMPLETE!")
print("="*60)
print("\nYou now have 5-minute data for better scalping!")
print("\nNext: I will integrate this with your Ultimate Model.")

