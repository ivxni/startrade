"""
Collect Historical Data for USDCAD and NZDUSD
"""

import MetaTrader5 as mt5
import pandas as pd
import yaml
from datetime import datetime, timedelta
import os


def load_config():
    """Load MT5 configuration"""
    with open('config/mt5_config.yaml', 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def connect_mt5(config):
    """Initialize and connect to MT5"""
    if not mt5.initialize():
        print(f"❌ MT5 initialization failed: {mt5.last_error()}")
        return False
    
    # Get mode (demo or live)
    mode = config['mt5']['trading']['mode']
    account_config = config['mt5'][mode]
    
    # Login
    account = account_config['account']
    password = account_config['password']
    server = account_config['server']
    
    if not mt5.login(account, password, server):
        print(f"❌ Login failed: {mt5.last_error()}")
        mt5.shutdown()
        return False
    
    print(f"✅ Connected to MT5 ({mode.upper()}) | Account: {account}")
    return True


def collect_data_for_symbol(symbol, months=3):
    """Collect historical data for a symbol (3 months for better features)"""
    print(f"\n📊 Collecting data for {symbol}...")
    
    # Calculate date range (3 months for robust features)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=months*30)
    
    print(f"   Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    
    # Fetch OHLC data (H1 timeframe)
    rates = mt5.copy_rates_range(symbol, mt5.TIMEFRAME_H1, start_date, end_date)
    
    if rates is None or len(rates) == 0:
        print(f"   ❌ No data received for {symbol}")
        return None
    
    # Convert to DataFrame
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    df.set_index('time', inplace=True)
    
    # Rename columns
    df.columns = ['open', 'high', 'low', 'close', 'tick_volume', 'spread', 'real_volume']
    
    print(f"   ✅ Collected {len(df)} bars ({len(df)/24:.1f} days)")
    
    # Save to CSV
    output_dir = 'data/collected'
    os.makedirs(output_dir, exist_ok=True)
    
    output_file = f"{output_dir}/{symbol}_H1_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.csv"
    df.to_csv(output_file)
    
    print(f"   💾 Saved to: {output_file}")
    
    return df


def main():
    """Main function"""
    print("="*80)
    print("  DATA COLLECTION FOR USDCAD & NZDUSD")
    print("="*80)
    
    # Load config
    config = load_config()
    
    # Connect to MT5
    if not connect_mt5(config):
        return
    
    # Symbols to collect
    symbols = ['USDCAD', 'NZDUSD']
    
    # Collect data for each symbol
    for symbol in symbols:
        df = collect_data_for_symbol(symbol, months=3)  # 3 months for better features
        
        if df is not None:
            print(f"   First bar: {df.index[0]}")
            print(f"   Last bar:  {df.index[-1]}")
            print(f"   Close: {df['close'].iloc[-1]:.5f}")
    
    # Disconnect
    mt5.shutdown()
    print("\n" + "="*80)
    print("✅ DATA COLLECTION COMPLETE!")
    print("="*80)
    print("\nNext steps:")
    print("  1. Train models: python train_v3_ultimate.py USDCAD")
    print("  2. Train models: python train_v3_ultimate.py NZDUSD")
    print("  3. Update auto_trader_mt5.py to include these symbols")


if __name__ == "__main__":
    main()

