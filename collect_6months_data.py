"""
COLLECT 60 DAYS OF HISTORICAL DATA FOR V3 TRAINING
Downloads 60 days of 5m data for EURUSD, GBPUSD, USDJPY
(Yahoo Finance limit for 5m intraday data)
"""

import sys
sys.path.append('src')

from data_collector import DataCollector
from datetime import datetime, timedelta
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def main():
    print("="*80)
    print("  COLLECTING 60 DAYS OF HISTORICAL DATA (5M)")
    print("="*80)
    print()
    print("  Symbols: EURUSD, GBPUSD, USDJPY")
    print("  Timeframe: 5m")
    print("  Period: 60 days (Yahoo Finance max for 5m)")
    print()
    print("="*80)
    print()
    
    # Initialize data collector
    dc = DataCollector("data")
    
    # Symbols to collect
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
    
    # Date range: 59 days (Yahoo Finance is strict about "within 60 days")
    # Use October 30, 2024 as end date (real current date, not system date)
    end_date = datetime(2024, 10, 30)
    start_date = end_date - timedelta(days=59)
    
    print(f"From: {start_date.strftime('%Y-%m-%d')}")
    print(f"To:   {end_date.strftime('%Y-%m-%d')}")
    print()
    
    results = []
    
    for i, symbol in enumerate(symbols, 1):
        print(f"[{i}/{len(symbols)}] Downloading {symbol}...")
        print("-" * 80)
        
        try:
            # Download data
            df = dc.download_forex_data(
                symbol=symbol,
                start_date=start_date.strftime('%Y-%m-%d'),
                end_date=end_date.strftime('%Y-%m-%d'),
                interval='5m'
            )
            
            if df is not None and len(df) > 0:
                # Data is already saved by download_forex_data
                filename = f"{symbol}_{start_date.strftime('%Y-%m-%d')}_{end_date.strftime('%Y-%m-%d')}_5m.csv"
                
                print(f"  [OK] Downloaded {len(df)} bars")
                print(f"  [OK] Saved to: data/{filename}")
                
                results.append({
                    'symbol': symbol,
                    'bars': len(df),
                    'filename': filename,
                    'success': True
                })
            else:
                print(f"  [ERROR] No data received for {symbol}")
                results.append({
                    'symbol': symbol,
                    'success': False
                })
        
        except Exception as e:
            print(f"  [ERROR] Failed to download {symbol}: {e}")
            results.append({
                'symbol': symbol,
                'success': False,
                'error': str(e)
            })
        
        print()
    
    # Summary
    print("="*80)
    print("  DOWNLOAD SUMMARY")
    print("="*80)
    print()
    
    successful = [r for r in results if r.get('success')]
    failed = [r for r in results if not r.get('success')]
    
    for result in successful:
        print(f"{result['symbol']}:")
        print(f"  [OK] {result['bars']:,} bars")
        print(f"  File: {result['filename']}")
        print()
    
    if failed:
        print("\nFailed:")
        for result in failed:
            error = result.get('error', 'Unknown error')
            print(f"  [X] {result['symbol']}: {error}")
        print()
    
    print("="*80)
    
    if len(successful) == len(symbols):
        print()
        print("[OK] ALL DOWNLOADS SUCCESSFUL!")
        print()
        print("Next Step:")
        print("  Run: train_v3_models.bat")
        print()
    else:
        print()
        print("[WARNING] Some downloads failed!")
        print()
    
    print("="*80)

if __name__ == '__main__':
    main()

