"""
Quick MT5 connection test script
Usage: python test_mt5.py --account XXX --password XXX --server XXX
"""
import MetaTrader5 as mt5
import json
import sys
import argparse

def test_connection(account, password, server):
    """Test MT5 connection and return account info"""
    try:
        # Initialize MT5
        if not mt5.initialize():
            return {"error": "Failed to initialize MT5", "balance": 0}
        
        # Try to login
        authorized = mt5.login(int(account), password=password, server=server)
        
        if not authorized:
            error_code = mt5.last_error()
            mt5.shutdown()
            return {
                "error": f"Login failed: {error_code}",
                "balance": 0
            }
        
        # Get account info
        account_info = mt5.account_info()
        
        if account_info is None:
            mt5.shutdown()
            return {"error": "Failed to get account info", "balance": 0}
        
        result = {
            "balance": account_info.balance,
            "equity": account_info.equity,
            "margin": account_info.margin,
            "free_margin": account_info.margin_free,
            "margin_level": account_info.margin_level if account_info.margin > 0 else 0,
            "leverage": account_info.leverage
        }
        
        mt5.shutdown()
        return result
        
    except Exception as e:
        return {"error": str(e), "balance": 0}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--account', required=True)
    parser.add_argument('--password', required=True)
    parser.add_argument('--server', required=True)
    args = parser.parse_args()
    
    result = test_connection(args.account, args.password, args.server)
    print(json.dumps(result))

