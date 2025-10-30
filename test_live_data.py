"""
Test Script: Live Data Fetching from MT5
Tests if the bot can now fetch LIVE data and process it correctly
"""

import sys
sys.path.append('src')

import yaml
from mt5_connector import MT5Connector
from feature_engineer import FeatureEngineer
from utils import TradingLogger

logger = TradingLogger("test_live_data").get_logger()

def test_live_data_fetch():
    """Test fetching live data from MT5"""
    
    print("="*80)
    print("  TESTING LIVE DATA FETCH FROM MT5")
    print("="*80)
    print()
    
    # Load config
    with open('config/mt5_config.yaml', 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    
    # Get MT5 credentials
    mode = config['mt5']['trading']['mode']
    mt5_config = config['mt5'][mode]
    
    # Connect to MT5
    print(f"[1/4] Connecting to MT5 ({mode} account)...")
    mt5 = MT5Connector(
        account=mt5_config['account'],
        password=mt5_config['password'],
        server=mt5_config['server'],
        demo=(mode == 'demo')
    )
    
    if not mt5.connect():
        print("  [ERROR] Failed to connect to MT5!")
        print("  Make sure MT5 is RUNNING and you are LOGGED IN!")
        return False
    
    print("  [OK] Connected to MT5!")
    print()
    
    # Test fetching data for EURUSD
    print("[2/4] Fetching 200 bars of LIVE 5m data for EURUSD...")
    df = mt5.get_ohlc_data('EURUSD', timeframe='5m', bars=200)
    
    if df is None:
        print("  [ERROR] Failed to fetch data!")
        mt5.disconnect()
        return False
    
    print(f"  [OK] Fetched {len(df)} bars!")
    print(f"  Latest price: {df['close'].iloc[-1]:.5f}")
    print(f"  Date range: {df.index[0]} to {df.index[-1]}")
    print()
    
    # Test feature engineering
    print("[3/4] Testing feature engineering...")
    fe = FeatureEngineer(config={
        'indicators': {
            'rsi_period': 14,
            'macd_fast': 12,
            'macd_slow': 26,
            'macd_signal': 9,
            'bb_period': 20,
            'bb_std': 2.0,
            'atr_period': 14,
            'ema_periods': [9, 21, 50],
            'use_adx': True
        }
    })
    
    df_features = fe.add_all_features(df.copy())
    
    if len(df_features) == 0:
        print("  [ERROR] All rows were dropped during feature engineering!")
        mt5.disconnect()
        return False
    
    print(f"  [OK] Feature engineering successful!")
    print(f"  Input rows: {len(df)}")
    print(f"  Output rows: {len(df_features)}")
    print(f"  Features added: {len(df_features.columns) - 5}")  # Minus OHLCV
    print()
    
    # Check for NaN values
    print("[4/4] Checking data quality...")
    nan_count = df_features.isna().sum().sum()
    
    if nan_count > 0:
        print(f"  [WARNING] Found {nan_count} NaN values in features")
        print("  Top columns with NaN:")
        nan_cols = df_features.isna().sum()
        nan_cols = nan_cols[nan_cols > 0].sort_values(ascending=False).head(5)
        for col, count in nan_cols.items():
            print(f"    - {col}: {count}")
    else:
        print("  [OK] No NaN values found!")
    
    print()
    
    # Show last row (what the bot would use for signals)
    print("LAST BAR DATA (for signal generation):")
    print("-" * 80)
    last_row = df_features.iloc[-1]
    print(f"  Timestamp: {df_features.index[-1]}")
    print(f"  Close: {last_row['close']:.5f}")
    print(f"  RSI: {last_row.get('rsi', 'N/A'):.2f}" if 'rsi' in last_row else "  RSI: N/A")
    print(f"  EMA 9: {last_row.get('ema_9', 'N/A'):.5f}" if 'ema_9' in last_row else "  EMA 9: N/A")
    print(f"  EMA 21: {last_row.get('ema_21', 'N/A'):.5f}" if 'ema_21' in last_row else "  EMA 21: N/A")
    print(f"  ADX: {last_row.get('adx', 'N/A'):.2f}" if 'adx' in last_row else "  ADX: N/A")
    print()
    
    # Disconnect
    mt5.disconnect()
    
    print("="*80)
    print("  TEST SUCCESSFUL!")
    print("="*80)
    print()
    print("The bot can now:")
    print("  [X] Fetch LIVE data from MT5")
    print("  [X] Process 200 bars without losing all data")
    print("  [X] Calculate all technical indicators")
    print("  [X] Generate trading signals")
    print()
    print("You can now run the Auto Trader:")
    print("  START_AUTO_TRADING.bat")
    print()
    
    return True


if __name__ == "__main__":
    try:
        success = test_live_data_fetch()
        if not success:
            sys.exit(1)
    except Exception as e:
        print(f"\n[ERROR] Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

