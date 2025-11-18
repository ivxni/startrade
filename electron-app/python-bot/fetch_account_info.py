"""
Fetch MT5 Account Info
Simple script to get account information from MT5 without running the bot
"""

import json
import argparse
import sys

try:
    import MetaTrader5 as mt5
except ImportError:
    print(json.dumps({"error": "MetaTrader5 not installed"}))
    sys.exit(1)


def fetch_account_info(account: int, password: str, server: str):
    """Fetch account info from MT5"""
    
    # Initialize MT5
    if not mt5.initialize():
        return {"error": f"MT5 initialization failed: {mt5.last_error()}"}
    
    try:
        # Login to MT5
        authorized = mt5.login(account, password=password, server=server)
        
        if not authorized:
            error = mt5.last_error()
            return {"error": f"MT5 login failed: {error}"}
        
        # Get account info
        account_info = mt5.account_info()
        
        if account_info is None:
            return {"error": "Failed to get account info"}
        
        # Convert to dict
        result = {
            "success": True,
            "account_number": account_info.login,
            "balance": account_info.balance,
            "equity": account_info.equity,
            "profit": account_info.profit,
            "margin": account_info.margin,
            "free_margin": account_info.margin_free,
            "margin_level": account_info.margin_level,
            "leverage": account_info.leverage,
            "currency": account_info.currency,
            "server": account_info.server,
            "name": account_info.name,
            "company": account_info.company
        }
        
        return result
        
    finally:
        mt5.shutdown()


def main():
    parser = argparse.ArgumentParser(description='Fetch MT5 Account Info')
    parser.add_argument('--account', type=int, required=True, help='MT5 account number')
    parser.add_argument('--password', type=str, required=True, help='MT5 password')
    parser.add_argument('--server', type=str, required=True, help='MT5 server')
    
    args = parser.parse_args()
    
    result = fetch_account_info(args.account, args.password, args.server)
    
    # Output as JSON
    print(json.dumps(result))


if __name__ == '__main__':
    main()

