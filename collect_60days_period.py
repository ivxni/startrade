"""
COLLECT 60 DAYS OF HISTORICAL DATA USING YAHOO PERIOD METHOD
Uses period="60d" instead of start/end dates
"""

import pandas as pd
import yfinance as yf
from datetime import datetime
import os

def download_with_period(symbol: str, period: str = "60d", interval: str = "5m"):
    """
    Download data using Yahoo Finance period parameter
    
    Args:
        symbol: Currency pair (e.g., EURUSD)
        period: Time period (e.g., "60d", "30d", "1mo")
        interval: Data interval (e.g., "5m", "1h")
    
    Returns:
        DataFrame with OHLCV data
    """
    # Add =X suffix for forex pairs
    yf_symbol = symbol + '=X'
    
    print(f"Downloading {symbol} with period={period}, interval={interval}...")
    
    try:
        # Download using period parameter (Yahoo's native method)
        ticker = yf.Ticker(yf_symbol)
        df = ticker.history(period=period, interval=interval)
        
        if df.empty:
            print(f"  [ERROR] No data downloaded for {symbol}")
            return None
        
        # Clean and prepare data
        df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
        df.columns = ['open', 'high', 'low', 'close', 'volume']
        df.index.name = 'timestamp'
        
        # Convert to timezone-naive
        if df.index.tz is not None:
            df.index = df.index.tz_localize(None)
        
        # Get date range for filename
        start_date = df.index.min().strftime('%Y-%m-%d')
        end_date = df.index.max().strftime('%Y-%m-%d')
        
        # Save to file
        filename = f"{symbol}_{start_date}_{end_date}_{interval}.csv"
        filepath = os.path.join("data", filename)
        df.to_csv(filepath)
        
        print(f"  [OK] Downloaded {len(df)} bars")
        print(f"  [OK] From {start_date} to {end_date}")
        print(f"  [OK] Saved to: {filepath}")
        
        return df
        
    except Exception as e:
        print(f"  [ERROR] Failed to download {symbol}: {e}")
        return None

def main():
    print("="*80)
    print("  COLLECTING 60 DAYS OF HISTORICAL DATA (5M)")
    print("  Using Yahoo Finance period='60d' parameter")
    print("="*80)
    print()
    
    # Symbols to collect
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
    
    results = []
    
    for i, symbol in enumerate(symbols, 1):
        print(f"[{i}/{len(symbols)}] {symbol}")
        print("-" * 80)
        
        df = download_with_period(symbol, period="60d", interval="5m")
        
        if df is not None:
            results.append({
                'symbol': symbol,
                'bars': len(df),
                'success': True
            })
        else:
            results.append({
                'symbol': symbol,
                'success': False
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
        print(f"[OK] {result['symbol']}: {result['bars']:,} bars")
    
    for result in failed:
        print(f"[X]  {result['symbol']}: Failed")
    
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

