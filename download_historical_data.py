"""
Download historical data for all trading symbols
- Timeframe: 15m (better signal quality than 5m)
- Period: 2 years (more training data)
- Source: Yahoo Finance + MT5 if available
"""
import yfinance as yf
import pandas as pd
import os
from datetime import datetime, timedelta
import MetaTrader5 as mt5
from pathlib import Path

# Symbols to download
SYMBOLS = ['EURUSD', 'GBPUSD', 'USDCAD', 'AUDUSD', 'NZDUSD']

# Yahoo Finance symbol mapping
YAHOO_SYMBOLS = {
    'EURUSD': 'EURUSD=X',
    'GBPUSD': 'GBPUSD=X',
    'USDJPY': 'USDJPY=X',
    'USDCAD': 'USDCAD=X',
    'AUDUSD': 'AUDUSD=X',
    'NZDUSD': 'NZDUSD=X',
    'XAUUSD': 'GC=F'  # Gold futures
}

def download_from_yahoo(symbol, period='2y', interval='1h'):
    """Download data from Yahoo Finance"""
    yahoo_symbol = YAHOO_SYMBOLS.get(symbol, f'{symbol}=X')
    
    print(f"\n[Yahoo] Downloading {symbol} ({yahoo_symbol})...")
    print(f"  Period: {period} | Interval: {interval}")
    
    try:
        # Download data
        ticker = yf.Ticker(yahoo_symbol)
        df = ticker.history(period=period, interval=interval)
        
        if df.empty:
            print(f"  [WARNING] No data returned from Yahoo Finance")
            return None
        
        # Clean and rename columns
        df = df.reset_index()
        df.columns = [col.lower() for col in df.columns]
        
        # Rename 'datetime' to 'timestamp' if needed
        if 'datetime' in df.columns:
            df.rename(columns={'datetime': 'timestamp'}, inplace=True)
        
        # Keep only OHLCV
        required_cols = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        df = df[[col for col in required_cols if col in df.columns]]
        
        print(f"  [OK] Downloaded {len(df)} bars")
        print(f"  [OK] Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        
        return df
        
    except Exception as e:
        print(f"  [ERROR] {e}")
        return None

def download_from_mt5(symbol, days=730, timeframe='1h'):
    """Download data from MT5 (if available)"""
    print(f"\n[MT5] Attempting to download {symbol}...")
    
    try:
        # Initialize MT5
        if not mt5.initialize():
            print(f"  [WARNING] MT5 not available")
            return None
        
        # Map timeframe
        tf_map = {
            '1m': mt5.TIMEFRAME_M1,
            '5m': mt5.TIMEFRAME_M5,
            '15m': mt5.TIMEFRAME_M15,
            '1h': mt5.TIMEFRAME_H1,
            '4h': mt5.TIMEFRAME_H4,
            '1d': mt5.TIMEFRAME_D1
        }
        
        mt5_timeframe = tf_map.get(timeframe, mt5.TIMEFRAME_M15)
        
        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days)
        
        # Get data
        rates = mt5.copy_rates_range(symbol, mt5_timeframe, start_date, end_date)
        
        if rates is None or len(rates) == 0:
            print(f"  [WARNING] No data from MT5")
            mt5.shutdown()
            return None
        
        # Convert to DataFrame
        df = pd.DataFrame(rates)
        df['timestamp'] = pd.to_datetime(df['time'], unit='s')
        df = df[['timestamp', 'open', 'high', 'low', 'close', 'tick_volume']]
        df.rename(columns={'tick_volume': 'volume'}, inplace=True)
        
        print(f"  [OK] Downloaded {len(df)} bars from MT5")
        print(f"  [OK] Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        
        mt5.shutdown()
        return df
        
    except Exception as e:
        print(f"  [ERROR] {e}")
        try:
            mt5.shutdown()
        except:
            pass
        return None

def save_data(df, symbol, timeframe='1h'):
    """Save data to CSV"""
    os.makedirs('data', exist_ok=True)
    
    filename = f'data/{symbol}_{timeframe}_2years.csv'
    df.to_csv(filename, index=False)
    
    print(f"  [SAVED] {filename} ({len(df)} bars)")
    return filename

def main():
    print("="*80)
    print("DOWNLOAD HISTORICAL DATA (1H TIMEFRAME)")
    print("="*80)
    print(f"\nSymbols: {', '.join(SYMBOLS)}")
    print("Timeframe: 1h (less noise, better accuracy!)")
    print("Period: 2 years")
    print("\n" + "="*80)
    
    results = {}
    
    for i, symbol in enumerate(SYMBOLS, 1):
        print(f"\n[{i}/{len(SYMBOLS)}] {symbol}")
        print("-"*80)
        
        # Try MT5 first (better quality for Forex)
        df = download_from_mt5(symbol, days=730, timeframe='1h')
        
        # Fallback to Yahoo Finance
        if df is None or len(df) < 500:  # 1h needs less bars minimum
            print(f"  [INFO] MT5 data insufficient, trying Yahoo Finance...")
            df = download_from_yahoo(symbol, period='2y', interval='1h')
        
        if df is not None and len(df) > 500:  # 1h needs less minimum
            filepath = save_data(df, symbol, timeframe='1h')
            results[symbol] = {
                'success': True,
                'bars': len(df),
                'file': filepath,
                'date_range': f"{df['timestamp'].min()} to {df['timestamp'].max()}"
            }
        else:
            results[symbol] = {
                'success': False,
                'error': 'Insufficient data'
            }
        
        print("-"*80)
    
    # Summary
    print("\n" + "="*80)
    print("DOWNLOAD SUMMARY")
    print("="*80)
    
    success_count = sum(1 for r in results.values() if r['success'])
    
    print(f"\nSuccessfully downloaded: {success_count}/{len(SYMBOLS)}")
    
    for symbol, result in results.items():
        if result['success']:
            print(f"\n[OK] {symbol}")
            print(f"     Bars: {result['bars']}")
            print(f"     File: {result['file']}")
            print(f"     Range: {result['date_range']}")
        else:
            print(f"\n[ERROR] {symbol}: {result.get('error', 'Unknown error')}")
    
    print("\n" + "="*80)
    print("[NEXT] Run: python train_regression_models.py")
    print("="*80 + "\n")

if __name__ == '__main__':
    main()

