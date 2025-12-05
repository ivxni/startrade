"""
StarTrade Trading Bot - Electron App Entry Point
Standalone bot that runs locally on user's Windows PC
"""
import os
import sys
import warnings

# Fix joblib/loky subprocess warning on Windows
# MUST be set BEFORE any sklearn/joblib imports!
os.environ['LOKY_MAX_CPU_COUNT'] = str(os.cpu_count() or 4)
os.environ['OMP_NUM_THREADS'] = str(os.cpu_count() or 4)
os.environ['JOBLIB_START_METHOD'] = 'loky'

# Suppress the specific subprocess warning from loky
warnings.filterwarnings('ignore', category=UserWarning, module='joblib')
warnings.filterwarnings('ignore', message='.*physical.*cores.*')

import asyncio
import argparse
import json
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

try:
    from trading_bot import TradingBot
    print("[BOT] OK Trading bot module imported successfully")
except ImportError as e:
    print(f"[BOT] ERROR Failed to import trading bot: {e}")
    sys.exit(1)


def print_json_log(level: str, message: str, data: dict = None):
    """Print JSON-formatted log for Electron to parse"""
    log_entry = {
        "timestamp": datetime.now().isoformat(),  # Use local time to match Electron
        "level": level,
        "message": message,
    }
    if data:
        log_entry["data"] = data
    
    # Print to stdout (Electron will capture this)
    print(json.dumps(log_entry), flush=True)


async def main():
    """Main entry point for the trading bot"""
    parser = argparse.ArgumentParser(description='StarTrade AI Trading Bot')
    parser.add_argument('--symbols', required=True, help='Comma-separated symbols to trade')
    parser.add_argument('--account', required=True, help='MT5 Account number')
    parser.add_argument('--password', required=True, help='MT5 Password')
    parser.add_argument('--server', required=True, help='MT5 Server')
    parser.add_argument('--max-risk', type=float, default=0.75, help='Max risk per trade (%)')
    parser.add_argument('--max-daily-loss', type=float, default=8.0, help='Max daily loss (%)')
    parser.add_argument('--max-positions', type=int, default=5, help='Max open positions')
    parser.add_argument('--min-confidence', type=float, default=55.0, help='Min confidence threshold (%)')
    
    args = parser.parse_args()
    
    # Parse symbols
    symbols = [s.strip().upper() for s in args.symbols.split(',')]
    
    print_json_log("info", "StarTrade Bot Starting...", {
        "symbols": symbols,
        "account": args.account,
        "server": args.server
    })
    
    # Risk settings
    risk_settings = {
        'max_risk_per_trade': args.max_risk,
        'max_daily_loss': args.max_daily_loss,
        'max_positions': args.max_positions,
        'min_confidence': args.min_confidence
    }
    
    print_json_log("info", "Risk Settings Applied", risk_settings)
    
    # Initialize bot
    try:
        bot = TradingBot(
            user_id='local_electron_user',
            mt5_account=args.account,
            mt5_password=args.password,
            mt5_server=args.server,
            risk_settings=risk_settings,
            symbols=symbols
        )
        
        print_json_log("success", "Bot initialized successfully")
        
    except Exception as e:
        print_json_log("error", f"Failed to initialize bot: {str(e)}")
        sys.exit(1)
    
    # Main bot loop
    scan_count = 0
    try:
        # Start Position Manager in parallel if available
        position_manager_task = None
        if bot.position_manager:
            position_manager_task = asyncio.create_task(bot.position_manager.start())
            print_json_log("success", "Position Manager running in background")
        
        while True:
            scan_count += 1
            print_json_log("info", f"Scan #{scan_count} - Checking markets...")
            
            # Scan for signals
            signals = await bot.scan_for_signals()
            
            if signals:
                print_json_log("success", f"Found {len(signals)} signal(s)!", {
                    "count": len(signals),
                    "signals": [
                        {
                            "symbol": s['symbol'],
                            "direction": s['direction'],
                            "confidence": f"{s.get('confidence', 0) * 100:.1f}%"
                        } for s in signals
                    ]
                })
                
                for signal in signals:
                    print_json_log("info", f"Signal: {signal['symbol']} {signal['direction']}")
                    
                    # Place trade
                    trade_result = await bot.place_trade(signal)
                    
                    if trade_result:
                        print_json_log("success", f"Trade placed: {signal['symbol']}", {
                            "symbol": signal['symbol'],
                            "direction": signal['direction'],
                            "entry_price": trade_result['entry_price'],
                            "lot_size": trade_result['volume']
                        })
                    else:
                        print_json_log("warning", f"Trade skipped (risk management)")
            else:
                print_json_log("info", "No signals found")
            
            # Wait 30 seconds before next scan
            await asyncio.sleep(30)
            
    except KeyboardInterrupt:
        print_json_log("info", "Bot stopped by user")
        if bot.position_manager:
            bot.position_manager.stop()
        if position_manager_task:
            position_manager_task.cancel()
    except Exception as e:
        print_json_log("error", f"Bot error: {str(e)}")
        if bot.position_manager:
            bot.position_manager.stop()
        sys.exit(1)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print_json_log("info", "Bot shutdown complete")
    except Exception as e:
        print_json_log("error", f"Fatal error: {str(e)}")
        sys.exit(1)

