"""
Collect 1-minute data for scalping
"""

import sys
sys.path.append('src')

from data_collector import DataCollector
from utils import TradingLogger
from datetime import datetime, timedelta

logger = TradingLogger("data_collection").get_logger()

print("="*60)
print("  COLLECTING 1-MINUTE DATA FOR SCALPING")
print("="*60)
print("\nDownloading 7 days of 1-minute data...")
print("(Yahoo Finance limit for 1m timeframe)\n")

dc = DataCollector("data")

# Calculate date range (7 days)
end_date = datetime.now().strftime('%Y-%m-%d')
start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

symbols = ['EURUSD', 'GBPUSD', 'USDJPY']

for i, symbol in enumerate(symbols, 1):
    print(f"[{i}/{len(symbols)}] Collecting {symbol}...")
    try:
        dc.download_forex_data(symbol, start_date, end_date, '1m')
        print(f"[OK] {symbol} data collected!")
    except Exception as e:
        print(f"[ERROR] Error collecting {symbol}: {e}")
    print()

print("="*60)
print("  DATA COLLECTION COMPLETE!")
print("="*60)
print("\nNext step: Test the strategy with:")
print("  python test_scalping_strategy.py")
print("\nOr start the live bot with:")
print("  python scalping_bot.py")

