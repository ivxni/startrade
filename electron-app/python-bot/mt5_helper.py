#!/usr/bin/env python3
"""
MT5 Helper - Standalone tool for getting MT5 account info and trades
Used by Electron app dashboard when Python is not available
"""

import sys
import json
import argparse
from datetime import datetime, timedelta, timezone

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
        
        # Use local "now" for selection window, but store timestamps as UTC/ms for frontend stability
        from_date = datetime.now() - timedelta(days=days)
        # FIX: Add 2 days to cover ALL server timezone differences (some servers are +12h)
        to_date = datetime.now() + timedelta(days=2)

        # IMPORTANT: Force MT5 terminal to (re)load history for the requested period.
        # Without this, MT5 can return partial history (visible as "gaps" in our dashboard).
        try:
            selected = mt5.history_select(from_date, to_date)
            debug(f"history_select({from_date} -> {to_date}) = {selected}, last_error={mt5.last_error()}")
        except Exception as e:
            debug(f"history_select failed: {e}")

        debug(f"Fetching deals from {from_date} to {to_date}")
        # group="*" makes sure we don't accidentally filter symbols
        deals = mt5.history_deals_get(from_date, to_date, group="*")
        debug(f"Raw deals count: {len(deals) if deals else 0}")
        
        trades = []
        if deals:
            for deal in deals:
                # Type 0 = BUY, Type 1 = SELL (skip balance operations, etc.)
                if deal.type in [0, 1]:
                    # Entry: 0=IN (open), 1=OUT (close), 2=INOUT (reverse), 3=OUT_BY
                    entry_map = {0: 'IN', 1: 'OUT', 2: 'INOUT', 3: 'OUT_BY'}
                    entry = entry_map.get(deal.entry, 'OUT')

                    # Robust Exit-Detection (SAFE):
                    # Some brokers/accounts can mislabel exits, but we MUST NOT treat
                    # commission-on-open as an exit. So we only override IN -> OUT if
                    # there is clear exit-like cashflow (profit or swap).
                    # (Commission can be charged on entry, which would otherwise mark
                    # new positions as "closed losses" in the dashboard.)
                    has_exit_like_cashflow = (deal.profit != 0) or (deal.swap != 0)
                    if entry == 'IN' and has_exit_like_cashflow:
                        entry = 'OUT'
                    
                    trades.append({
                        "ticket": deal.ticket,
                        "order": getattr(deal, "order", None),
                        "position_id": getattr(deal, "position_id", None),
                        "symbol": deal.symbol,
                        "type": "BUY" if deal.type == 0 else "SELL",
                        "entry": entry,
                        "volume": deal.volume,
                        "price": deal.price,
                        "profit": deal.profit,
                        "commission": deal.commission,
                        "swap": deal.swap,
                        # Frontend-friendly timestamp: milliseconds since epoch (UTC)
                        "time": int(getattr(deal, "time_msc", deal.time * 1000)),
                        # Debug-only (useful when comparing with MT5 terminal time)
                        "time_iso_utc": datetime.fromtimestamp(deal.time, tz=timezone.utc).isoformat(),
                        "comment": deal.comment
                    })
        
        # Sort by time descending (newest first)
        trades.sort(key=lambda x: x.get('time', 0), reverse=True)
        debug(f"Filtered trades count: {len(trades)}")
        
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
                    "time": int(pos.time * 1000),
                    "time_iso_utc": datetime.fromtimestamp(pos.time, tz=timezone.utc).isoformat()
                })
        
        mt5.shutdown()
        debug(f"Success! Found {len(trades)} trades, {len(open_positions)} open positions")
        
        # Calculate performance per symbol (only for closed trades = entry OUT)
        performance = {}
        symbols = set(t['symbol'] for t in trades if t.get('symbol'))
        for symbol in symbols:
            symbol_trades = [t for t in trades if t['symbol'] == symbol and t.get('entry') == 'OUT']
            if symbol_trades:
                wins = [t for t in symbol_trades if t['profit'] > 0]
                losses = [t for t in symbol_trades if t['profit'] < 0]
                total_profit = sum(t['profit'] for t in wins)
                total_loss = abs(sum(t['profit'] for t in losses))
                
                performance[symbol] = {
                    'total_trades': len(symbol_trades),
                    'winning_trades': len(wins),
                    'win_rate': (len(wins) / len(symbol_trades) * 100) if symbol_trades else 0,
                    'profit_factor': (total_profit / total_loss) if total_loss > 0 else (999 if total_profit > 0 else 0)
                }
        
        return {
            "trades": trades,
            "open_positions": open_positions,
            "total_trades": len(trades),
            "total_open": len(open_positions),
            "performance": performance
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
