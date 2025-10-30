"""
Test MT5 Connection
Quick test to verify MT5 is properly configured
"""

import sys
sys.path.append('src')

from mt5_connector import MT5Connector
import yaml

print("="*80)
print("MT5 CONNECTION TEST")
print("="*80)
print()

# Check if config exists
try:
    with open('config/mt5_config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    print("[OK] Config file loaded")
except Exception as e:
    print(f"[ERROR] Failed to load config: {e}")
    print("\nPlease create config/mt5_config.yaml")
    print("See MT5_SETUP_GUIDE.md for instructions")
    sys.exit(1)

# Get credentials
mode = config['mt5']['trading']['mode']
mt5_config = config['mt5'][mode]

account = mt5_config['account']
password = mt5_config['password']
server = mt5_config['server']

print(f"[OK] Mode: {mode.upper()}")
print(f"[OK] Account: {account}")
print(f"[OK] Server: {server}")
print()

# Check if configured
if account == 0000000 or password == "yourpassword":
    print("[ERROR] MT5 account not configured!")
    print()
    print("Please edit config/mt5_config.yaml with your MT5 credentials:")
    print("  1. Account number (oben rechts in MT5)")
    print("  2. Password (dein Login Passwort)")
    print("  3. Server name (z.B. 'BlackBull-Demo')")
    print()
    print("See MT5_SETUP_GUIDE.md for detailed instructions")
    sys.exit(1)

print("Connecting to MT5...")
print()

# Test connection
mt5 = MT5Connector(
    account=account,
    password=password,
    server=server,
    demo=(mode == 'demo')
)

if mt5.connect():
    print()
    print("="*80)
    print("[SUCCESS] MT5 CONNECTION SUCCESSFUL!")
    print("="*80)
    print()
    
    # Get account info
    account_info = mt5.get_account_info()
    if account_info:
        print("Account Information:")
        print(f"  Balance:      ${account_info['balance']:.2f}")
        print(f"  Equity:       ${account_info['equity']:.2f}")
        print(f"  Free Margin:  ${account_info['free_margin']:.2f}")
        print(f"  Margin Level: {account_info['margin_level']:.1f}%")
        print(f"  Leverage:     1:{account_info['leverage']}")
        print()
    
    # Test symbol access
    print("Testing symbol access...")
    symbols = ['EURUSD', 'GBPUSD', 'USDJPY']
    for symbol in symbols:
        info = mt5.get_symbol_info(symbol)
        if info:
            print(f"  [OK] {symbol}: Bid={info['bid']:.5f}, Ask={info['ask']:.5f}, Spread={info['spread']} points")
        else:
            print(f"  [WARNING] {symbol}: Not available")
    print()
    
    mt5.disconnect()
    
    print("="*80)
    print("[OK] YOU ARE READY TO TRADE!")
    print("="*80)
    print()
    print("Next steps:")
    print("  1. Collect 5m data: python collect_5m_data.py")
    print("  2. Start auto trader: python auto_trader_mt5.py")
    print("  3. Or use signal bot: python signal_bot.py")
    print()
    print("See PHASE1_GUIDE.md and MT5_SETUP_GUIDE.md for more info")
    print("="*80)
    
else:
    print()
    print("="*80)
    print("[FAILED] MT5 CONNECTION FAILED!")
    print("="*80)
    print()
    print("Troubleshooting:")
    print("  1. Is MT5 terminal running?")
    print("  2. Are you logged in to MT5?")
    print("  3. Is 'Algorithmic Trading' enabled in MT5?")
    print("     (Tools -> Options -> Expert Advisors)")
    print("  4. Are your credentials correct in config/mt5_config.yaml?")
    print("  5. Is the server name correct?")
    print()
    print("See MT5_SETUP_GUIDE.md for detailed instructions")
    print("="*80)
    sys.exit(1)

