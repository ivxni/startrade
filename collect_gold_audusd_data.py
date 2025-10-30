"""
Collect historical data for XAUUSD (Gold) and AUDUSD from MT5
Required before training models for these symbols
"""
import MetaTrader5 as mt5
from datetime import datetime, timedelta
import pandas as pd
import yaml
import os
import sys

def load_config():
    """Load MT5 configuration"""
    with open('config/mt5_config.yaml', 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)

def initialize_mt5(config):
    """Initialize MT5 connection"""
    if not mt5.initialize():
        print(f"❌ MT5 initialization failed: {mt5.last_error()}")
        return False
    
    # Get mode (demo or live)
    mode = config['mt5']['trading']['mode']
    
    # Login
    account = config['mt5'][mode]['account']
    password = config['mt5'][mode]['password']
    server = config['mt5'][mode]['server']
    
    if not mt5.login(account, password=password, server=server):
        print(f"❌ MT5 login failed: {mt5.last_error()}")
        mt5.shutdown()
        return False
    
    print(f"✅ Connected to MT5 ({mode.upper()}): {account} @ {server}")
    return True

def collect_data_for_symbol(symbol, months=3):
    """Collect historical data for a symbol (3 months for better features)"""
    print(f"\n{'='*80}")
    print(f"Collecting data for {symbol}...")
    print(f"{'='*80}")
    
    # Check if symbol is available
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        print(f"❌ Symbol {symbol} not found on broker")
        print("   Try these alternatives:")
        print("   - XAUUSD might be: GOLD, XAUUSD.z, XAU/USD")
        print("   - AUDUSD might be: AUDUSD.z, AUD/USD")
        return False
    
    if not symbol_info.visible:
        print(f"⚠️ {symbol} is not visible, trying to enable...")
        if not mt5.symbol_select(symbol, True):
            print(f"❌ Failed to enable {symbol}")
            return False
    
    # Calculate date range (3 months for better multi-asset correlations)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=months*30)
    
    print(f"📅 Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
    
    # Fetch 5m data
    print(f"⏳ Fetching 5-minute bars...")
    rates = mt5.copy_rates_range(symbol, mt5.TIMEFRAME_M5, start_date, end_date)
    
    if rates is None or len(rates) == 0:
        print(f"❌ No data received for {symbol}: {mt5.last_error()}")
        return False
    
    # Convert to DataFrame
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    
    # Rename columns
    df.rename(columns={
        'time': 'timestamp',
        'open': 'open',
        'high': 'high',
        'low': 'low',
        'close': 'close',
        'tick_volume': 'volume'
    }, inplace=True)
    
    # Select required columns
    df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']]
    
    # Save to CSV
    os.makedirs('data', exist_ok=True)
    start_str = start_date.strftime('%Y-%m-%d')
    end_str = end_date.strftime('%Y-%m-%d')
    filename = f"data/{symbol}_{start_str}_{end_str}_5m.csv"
    
    df.to_csv(filename, index=False)
    
    print(f"✅ Saved {len(df)} bars to {filename}")
    print(f"   Date range: {df['timestamp'].min()} to {df['timestamp'].max()}")
    
    return True

def main():
    print("="*80)
    print("COLLECTING DATA FOR GOLD (XAUUSD) AND AUDUSD")
    print("="*80)
    print()
    print("⚠️ WICHTIG:")
    print("  - MT5 Terminal muss LAUFEN sein!")
    print("  - Du musst EINGELOGGT sein!")
    print()
    
    # Load config
    try:
        config = load_config()
    except Exception as e:
        print(f"❌ Failed to load config: {e}")
        return
    
    # Initialize MT5
    if not initialize_mt5(config):
        return
    
    try:
        # Collect data for both symbols (3 months for better features)
        symbols = ['XAUUSD', 'AUDUSD']
        success_count = 0
        
        for symbol in symbols:
            if collect_data_for_symbol(symbol, months=3):
                success_count += 1
        
        print()
        print("="*80)
        if success_count == len(symbols):
            print("✅ DATA COLLECTION COMPLETE!")
            print("="*80)
            print()
            print(f"✅ Successfully collected data for {success_count}/{len(symbols)} symbols")
            print()
            print("Next steps:")
            print("  1. Train XAUUSD model:  python train_v3_ultimate.py XAUUSD")
            print("  2. Train AUDUSD model:  python train_v3_ultimate.py AUDUSD")
            print("  3. Run bot:             python auto_trader_mt5.py")
            print()
        else:
            print("⚠️ PARTIAL SUCCESS")
            print("="*80)
            print()
            print(f"⚠️ Collected data for {success_count}/{len(symbols)} symbols")
            print()
            if success_count > 0:
                print("You can still train the models that have data!")
            else:
                print("❌ No data collected. Check:")
                print("  - MT5 is running and logged in")
                print("  - Symbol names match your broker")
                print("  - You have market watch access")
        print("="*80)
        
    finally:
        mt5.shutdown()
        print("\n✅ MT5 connection closed")

if __name__ == "__main__":
    main()

