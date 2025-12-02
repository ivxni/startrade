#!/usr/bin/env python3
"""
MT5 Helper - Standalone tool for getting MT5 account info and trades
Used by Electron app dashboard when Python is not available
"""

import sys
import json
import argparse
from datetime import datetime, timedelta

def debug(msg):
    """Print debug message to stderr"""
    print(f"[MT5Helper] {msg}", file=sys.stderr, flush=True)

def get_account_info(login, password, server):
    """Get MT5 account information"""
    debug(f"get_account_info called: login={login}, server={server}")
    
    try:
        debug("Importing MetaTrader5...")
        import MetaTrader5 as mt5
        debug(f"MetaTrader5 imported, version: {mt5.__version__}")
        
        debug("Initializing MT5...")
        if not mt5.initialize():
            error = mt5.last_error()
            debug(f"Initialize failed: {error}")
            return {"error": f"Failed to initialize MT5: {error}. Make sure MetaTrader 5 is installed and running."}
        
        debug("MT5 initialized, logging in...")
        authorized = mt5.login(int(login), password=password, server=server)
        if not authorized:
            error = mt5.last_error()
            debug(f"Login failed: {error}")
            mt5.shutdown()
            return {"error": f"Login failed: {error[1] if error else 'Unknown error'}"}
        
        debug("Login successful, getting account info...")
        account_info = mt5.account_info()
        if account_info is None:
            debug("Failed to get account info")
            mt5.shutdown()
            return {"error": "Failed to get account info"}
        
        result = {
            "balance": account_info.balance,
            "equity": account_info.equity,
            "profit": account_info.profit,
            "margin": account_info.margin,
            "margin_free": account_info.margin_free,
            "margin_level": account_info.margin_level if account_info.margin_level else 0,
            "leverage": account_info.leverage,
            "currency": account_info.currency,
            "server": account_info.server,
            "name": account_info.name,
            "login": account_info.login
        }
        
        debug(f"Success! Balance: {account_info.balance} {account_info.currency}")
        mt5.shutdown()
        return result
        
    except ImportError as e:
        debug(f"ImportError: {e}")
        return {"error": f"MetaTrader5 module not installed: {e}"}
    except Exception as e:
        debug(f"Exception: {e}")
        return {"error": str(e)}

def get_trades(login, password, server, days=30):
    """Get trade history from MT5"""
    debug(f"get_trades called: login={login}, server={server}, days={days}")
    
    try:
        import MetaTrader5 as mt5
        
        if not mt5.initialize():
            error = mt5.last_error()
            return {"error": f"Failed to initialize MT5: {error}"}
        
        authorized = mt5.login(int(login), password=password, server=server)
        if not authorized:
            error = mt5.last_error()
            mt5.shutdown()
            return {"error": f"Login failed: {error[1] if error else 'Unknown error'}"}
        
        from_date = datetime.now() - timedelta(days=days)
        to_date = datetime.now()
        
        deals = mt5.history_deals_get(from_date, to_date)
        
        trades = []
        if deals:
            for deal in deals:
                if deal.type in [0, 1]:
                    trades.append({
                        "ticket": deal.ticket,
                        "symbol": deal.symbol,
                        "type": "BUY" if deal.type == 0 else "SELL",
                        "volume": deal.volume,
                        "price": deal.price,
                        "profit": deal.profit,
                        "commission": deal.commission,
                        "swap": deal.swap,
                        "time": datetime.fromtimestamp(deal.time).isoformat(),
                        "comment": deal.comment
                    })
        
        positions = mt5.positions_get()
        open_positions = []
        if positions:
            for pos in positions:
                open_positions.append({
                    "ticket": pos.ticket,
                    "symbol": pos.symbol,
                    "type": "BUY" if pos.type == 0 else "SELL",
                    "volume": pos.volume,
                    "price_open": pos.price_open,
                    "price_current": pos.price_current,
                    "profit": pos.profit,
                    "sl": pos.sl,
                    "tp": pos.tp,
                    "time": datetime.fromtimestamp(pos.time).isoformat()
                })
        
        mt5.shutdown()
        debug(f"Success! Found {len(trades)} trades, {len(open_positions)} open positions")
        
        return {
            "trades": trades,
            "open_positions": open_positions,
            "total_trades": len(trades),
            "total_open": len(open_positions)
        }
        
    except ImportError as e:
        return {"error": f"MetaTrader5 module not installed: {e}"}
    except Exception as e:
        return {"error": str(e)}

def main():
    debug("MT5 Helper starting...")
    debug(f"Python version: {sys.version}")
    debug(f"Arguments: {sys.argv}")
    
    try:
        parser = argparse.ArgumentParser(description='MT5 Helper Tool')
        parser.add_argument('command', choices=['account', 'trades'], help='Command to execute')
        parser.add_argument('--login', required=True, help='MT5 login')
        parser.add_argument('--password', required=True, help='MT5 password')
        parser.add_argument('--server', required=True, help='MT5 server')
        parser.add_argument('--days', type=int, default=30, help='Days of history')
        
        args = parser.parse_args()
        
        if args.command == 'account':
            result = get_account_info(args.login, args.password, args.server)
        elif args.command == 'trades':
            result = get_trades(args.login, args.password, args.server, args.days)
        else:
            result = {"error": "Unknown command"}
        
        # Output JSON to stdout
        print(json.dumps(result), flush=True)
        
    except Exception as e:
        debug(f"Fatal error: {e}")
        print(json.dumps({"error": str(e)}), flush=True)
        sys.exit(1)

if __name__ == '__main__':
    main()
