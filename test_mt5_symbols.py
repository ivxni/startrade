"""
Test if MT5 can access XAUUSD and AUDUSD
"""
import MetaTrader5 as mt5
import yaml

# Load config
with open('config/mt5_config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

mode = config['mt5']['trading']['mode']
mt5_config = config['mt5'][mode]

# Initialize MT5
if not mt5.initialize():
    print(f"❌ MT5 initialization failed: {mt5.last_error()}")
    exit(1)

# Login
if not mt5.login(mt5_config['account'], password=mt5_config['password'], server=mt5_config['server']):
    print(f"❌ MT5 login failed: {mt5.last_error()}")
    mt5.shutdown()
    exit(1)

print(f"✅ Connected to MT5 ({mode.upper()})")
print()

# Test symbols
test_symbols = ['EURUSD', 'GBPUSD', 'USDJPY', 'XAUUSD', 'AUDUSD']

for symbol in test_symbols:
    print(f"Testing {symbol}...")
    
    # Check if symbol exists
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        print(f"  ❌ Symbol not found!")
        continue
    
    # Check if visible
    if not symbol_info.visible:
        print(f"  ⚠️ Symbol not visible, trying to enable...")
        if mt5.symbol_select(symbol, True):
            print(f"  ✅ Symbol enabled!")
        else:
            print(f"  ❌ Could not enable symbol!")
            continue
    else:
        print(f"  ✅ Symbol is visible")
    
    # Try to get data
    rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M5, 0, 10)
    if rates is None or len(rates) == 0:
        print(f"  ❌ No data available! Error: {mt5.last_error()}")
    else:
        print(f"  ✅ Got {len(rates)} bars!")
    
    print()

mt5.shutdown()
print("✅ Test complete!")

