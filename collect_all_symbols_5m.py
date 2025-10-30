"""
Collect 5-minute data for all trading symbols
"""

import sys
sys.path.append('src')

from data_collector import DataCollector
from utils import TradingLogger
from datetime import datetime, timedelta

logger = TradingLogger("data_collection").get_logger()

print("="*80)
print("  COLLECTING 5-MINUTE DATA FOR ALL SYMBOLS")
print("="*80)
print("\nDownloading data for:")
print("  - EURUSD")
print("  - GBPUSD")
print("  - USDJPY")
print("  - XAUUSD (Gold)")
print("\nTimeframe: 5 minutes")
print("Period: Last 30 days (Yahoo Finance limit)")
print("="*80)
print()

dc = DataCollector("data")

# Calculate date range (30 days for 5m data)
end_date = datetime.now().strftime('%Y-%m-%d')
start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD']

print(f"Date Range: {start_date} to {end_date}")
print()

for i, symbol in enumerate(symbols, 1):
    print(f"[{i}/{len(symbols)}] Collecting {symbol}...")
    try:
        # XAUUSD = Gold (GC=F on Yahoo Finance)
        if symbol == 'XAUUSD':
            # Use GC=F (Gold Futures) for XAUUSD
            import yfinance as yf
            ticker = yf.Ticker('GC=F')
            data = ticker.history(start=start_date, end=end_date, interval='5m')
            
            if not data.empty:
                # Convert to standard OHLCV format
                data = data[['Open', 'High', 'Low', 'Close', 'Volume']]
                data.columns = ['open', 'high', 'low', 'close', 'volume']
                data.index.name = 'timestamp'
                
                # Remove timezone
                if data.index.tz is not None:
                    data.index = data.index.tz_localize(None)
                
                # Save with XAUUSD name
                filename = f"data/{symbol}_{start_date}_{end_date}_5m.csv"
                data.to_csv(filename)
                print(f"  [OK] {symbol} collected! ({len(data)} bars)")
                logger.info(f"Downloaded {len(data)} bars for {symbol}")
            else:
                print(f"  [WARNING] No data for {symbol}")
                logger.warning(f"No data downloaded for {symbol}")
        else:
            # Standard forex download
            dc.download_forex_data(symbol, start_date, end_date, '5m')
            print(f"  [OK] {symbol} collected!")
    except Exception as e:
        print(f"  [ERROR] Error collecting {symbol}: {e}")
        logger.error(f"Error collecting {symbol}: {e}")
    print()

print("="*80)
print("  DATA COLLECTION COMPLETE!")
print("="*80)
print("\nNext step: Train models for all symbols:")
print("  python train_all_symbols.py")
print("="*80)

