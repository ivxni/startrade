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

# FORCE UTF-8 ENCODING FOR STDOUT/STDERR (Windows Fix)
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

try:
    from trading_bot import TradingBot
    print("[BOT] OK Trading bot module imported successfully")
except ImportError as e:
    print(f"[BOT] ERROR Failed to import trading bot: {e}")
    sys.exit(1)

try:
    from xau_rapid_scalper import XauRapidScalper, XauRapidConfig
except Exception:
    XauRapidScalper = None
    XauRapidConfig = None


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
    parser.add_argument('--mode', default='ai', choices=['ai', 'xau_rapid'], help='Bot mode: ai (default) or xau_rapid')
    parser.add_argument('--symbols', required=True, help='Comma-separated symbols to trade')
    parser.add_argument('--account', required=True, help='MT5 Account number')
    parser.add_argument('--password', required=True, help='MT5 Password')
    parser.add_argument('--server', required=True, help='MT5 Server')
    parser.add_argument('--max-risk', type=float, default=0.75, help='Max risk per trade (percent)')
    parser.add_argument('--max-daily-loss', type=float, default=8.0, help='Max daily loss (percent)')
    parser.add_argument('--max-positions', type=int, default=5, help='Max open positions')
    parser.add_argument('--min-confidence', type=float, default=80.0, help='Min confidence threshold (percent, 0-100). Unified at 80% per project plan.')

    # XAU Rapid Scalper params (only used in --mode xau_rapid)
    parser.add_argument('--xau-lot', type=float, default=0.02, help='XAU lot size per entry')
    parser.add_argument('--xau-burst', type=int, default=5, help='How many scale-in entries per cycle')
    parser.add_argument('--xau-target-usd', type=float, default=5.0, help='Close when floating profit >= target (USD)')
    parser.add_argument('--xau-max-spread-pips', type=float, default=3.5, help='Max spread in XAU pips (pip_size=0.1)')
    parser.add_argument('--xau-max-hold-ms', type=int, default=30000, help='Force close after this time (ms)')
    parser.add_argument('--xau-grace-hold-ms', type=int, default=15000, help='Extra time to recover if slightly negative (ms)')
    parser.add_argument('--xau-max-loss-usd', type=float, default=30.0, help='Hard stop-loss per cycle (USD)')
    parser.add_argument('--xau-poll-ms', type=int, default=150, help='Polling interval (ms)')
    parser.add_argument('--xau-cooldown-ms', type=int, default=400, help='Cooldown between cycles (ms)')
    
    args = parser.parse_args()
    
    # Parse symbols
    symbols = [s.strip().upper() for s in args.symbols.split(',')]
    
    # SAFETY: Automatically remove known bad performers if present
    # USDJPY has improved to 87.3% (V5 Recovery) -> Re-enabled!
    # if 'USDJPY' in symbols:
    #     print_json_log("warning", "Removing USDJPY from symbols (Safety Protocol: Low Accuracy)")
    #     symbols.remove('USDJPY')
    # if 'USDJPYP' in symbols:
    #     print_json_log("warning", "Removing USDJPYp from symbols (Safety Protocol: Low Accuracy)")
    #     symbols.remove('USDJPYP')
        
    print_json_log("info", "StarTrade Bot Starting...", {
        "mode": args.mode,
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
    
    # Initialize MT5 early (shared for both modes)
    try:
        import MetaTrader5 as mt5
        mt5.shutdown()
        if not mt5.initialize():
            print_json_log("error", "Failed to initialize MT5 terminal")
            sys.exit(1)
        if not mt5.login(int(args.account), password=args.password, server=args.server):
            err = mt5.last_error()
            print_json_log("error", f"MT5 login failed: {err}")
            sys.exit(1)
    except Exception as e:
        print_json_log("error", f"Failed to initialize MT5: {str(e)}")
        sys.exit(1)

    # MODE: XAU Rapid Scalper (experimental ultra-fast scalper)
    if args.mode == 'xau_rapid':
        if XauRapidScalper is None:
            print_json_log("error", "XAU Rapid Scalper module not available")
            sys.exit(1)

        # Resolve broker-specific symbol name for XAU (e.g., XAUUSDm, XAUUSD.r)
        xau_symbol = "XAUUSD"
        try:
            if mt5.symbol_info(xau_symbol) is None:
                syms = mt5.symbols_get()
                found = None
                if syms:
                    for s in syms:
                        name = getattr(s, "name", "") or ""
                        upper = name.upper()
                        if upper.startswith("XAUUSD") or ("XAU" in upper and "USD" in upper) or upper.startswith("GOLD"):
                            found = name
                            break
                if found:
                    xau_symbol = found
        except Exception:
            pass

        cfg = XauRapidConfig(
            symbol=xau_symbol,
            # Use momentum-based direction by default (reduces random entries)
            direction="MOMENTUM",
            lot=float(args.xau_lot),
            burst_count=int(args.xau_burst),
            target_profit_usd=float(args.xau_target_usd),
            max_spread_pips=float(args.xau_max_spread_pips),
            max_hold_ms=int(args.xau_max_hold_ms),
            grace_hold_ms=int(args.xau_grace_hold_ms),
            max_loss_usd=float(args.xau_max_loss_usd),
            poll_ms=int(args.xau_poll_ms),
            cooldown_ms=int(args.xau_cooldown_ms),
        )

        scalper = XauRapidScalper(mt5=mt5, logger=print_json_log, config=cfg)
        print_json_log("success", "XAU Rapid Scalper initialized", {
            "symbol": cfg.symbol,
            "lot": cfg.lot,
            "burst": cfg.burst_count,
            "target_usd": cfg.target_profit_usd
        })

        try:
            await scalper.run()
        except KeyboardInterrupt:
            print_json_log("info", "XAU Rapid Scalper stopped by user")
        except Exception as e:
            print_json_log("error", f"XAU Rapid Scalper error: {str(e)}")
        finally:
            try:
                mt5.shutdown()
            except Exception:
                pass
        return

    # MODE: Standard AI trading bot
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
