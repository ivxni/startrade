"""
Fetch MT5 Trade History
Simple script to get trade history from MT5 without running the bot
"""

import json
import argparse
import sys
from datetime import datetime, timedelta

try:
    import MetaTrader5 as mt5
except ImportError:
    print(json.dumps({"error": "MetaTrader5 not installed"}))
    sys.exit(1)


def fetch_trades(account: int, password: str, server: str, days: int = 30):
    """Fetch trade history from MT5"""
    
    # Initialize MT5
    if not mt5.initialize():
        return {"error": f"MT5 initialization failed: {mt5.last_error()}"}
    
    try:
        # Login to MT5
        authorized = mt5.login(account, password=password, server=server)
        
        if not authorized:
            error = mt5.last_error()
            return {"error": f"MT5 login failed: {error}"}
        
        # Get trade history
        from_date = datetime.now() - timedelta(days=days)
        to_date = datetime.now()
        
        deals = mt5.history_deals_get(from_date, to_date)
        
        if deals is None:
            return {"success": True, "trades": [], "performance": {}}
        
        # Convert deals to list of dicts
        trades_list = []
        performance_by_symbol = {}
        
        for deal in deals:
            # Skip balance operations and other non-trade deals
            if deal.entry not in [mt5.DEAL_ENTRY_IN, mt5.DEAL_ENTRY_OUT]:
                continue
            
            # Skip if not a forex trade
            if not deal.symbol:
                continue
            
            trade_dict = {
                "ticket": deal.ticket,
                "time": datetime.fromtimestamp(deal.time).isoformat(),
                "type": "BUY" if deal.type == mt5.DEAL_TYPE_BUY else "SELL",
                "entry": "IN" if deal.entry == mt5.DEAL_ENTRY_IN else "OUT",
                "symbol": deal.symbol,
                "volume": deal.volume,
                "price": deal.price,
                "profit": deal.profit,
                "commission": deal.commission,
                "swap": deal.swap,
                "comment": deal.comment or ""
            }
            
            trades_list.append(trade_dict)
            
            # Calculate performance by symbol
            symbol = deal.symbol
            if symbol not in performance_by_symbol:
                performance_by_symbol[symbol] = {
                    "total_trades": 0,
                    "winning_trades": 0,
                    "losing_trades": 0,
                    "total_profit": 0,
                    "total_loss": 0,
                    "win_rate": 0,
                    "profit_factor": 0
                }
            
            perf = performance_by_symbol[symbol]
            
            # Only count OUT deals for statistics
            if deal.entry == mt5.DEAL_ENTRY_OUT:
                perf["total_trades"] += 1
                
                if deal.profit > 0:
                    perf["winning_trades"] += 1
                    perf["total_profit"] += deal.profit
                elif deal.profit < 0:
                    perf["losing_trades"] += 1
                    perf["total_loss"] += abs(deal.profit)
        
        # Calculate final statistics
        for symbol, perf in performance_by_symbol.items():
            if perf["total_trades"] > 0:
                perf["win_rate"] = (perf["winning_trades"] / perf["total_trades"]) * 100
            
            if perf["total_loss"] > 0:
                perf["profit_factor"] = perf["total_profit"] / perf["total_loss"]
            elif perf["total_profit"] > 0:
                perf["profit_factor"] = 999  # Infinite
        
        # Sort trades by time (newest first)
        trades_list.sort(key=lambda x: x["time"], reverse=True)
        
        result = {
            "success": True,
            "trades": trades_list,
            "performance": performance_by_symbol,
            "total_trades": len(trades_list)
        }
        
        return result
        
    finally:
        mt5.shutdown()


def main():
    parser = argparse.ArgumentParser(description='Fetch MT5 Trade History')
    parser.add_argument('--account', type=int, required=True, help='MT5 account number')
    parser.add_argument('--password', type=str, required=True, help='MT5 password')
    parser.add_argument('--server', type=str, required=True, help='MT5 server')
    parser.add_argument('--days', type=int, default=30, help='Number of days to fetch')
    
    args = parser.parse_args()
    
    result = fetch_trades(args.account, args.password, args.server, args.days)
    
    # Output as JSON
    print(json.dumps(result))


if __name__ == '__main__':
    main()

