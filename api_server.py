"""
FastAPI Backend for Trading Dashboard
Provides REST API for Electron frontend
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import sys
import os

sys.path.append('src')

from trade_database import TradeDatabase
from adaptive_parameter_manager import AdaptiveParameterManager
import yaml

app = FastAPI(title="StarTrade API", version="1.0.0")

# CORS für Electron
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Electron läuft auf localhost
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load config
with open('config/mt5_config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

# Database
db = TradeDatabase()

# Adaptive Parameters
apm = AdaptiveParameterManager(db)

# Bot instance (global)
bot = None
bot_thread = None


class BotConfig(BaseModel):
    """Bot configuration"""
    symbols: List[str] = ['EURUSD', 'GBPUSD', 'USDJPY']
    hours: int = 4


@app.get("/")
async def root():
    """Health check"""
    return {
        "status": "online",
        "service": "StarTrade API",
        "version": "1.0.0"
    }


@app.get("/api/account")
async def get_account():
    """Get MT5 account info"""
    try:
        # Try to get real MT5 data
        from mt5_connector import MT5Connector
        
        mt5_config = config['mt5']['demo']
        mt5 = MT5Connector(
            mt5_config['account'],
            mt5_config['password'],
            mt5_config['server'],
            demo=True
        )
        
        if mt5.connect():
            account_info = mt5.get_account_info()
            mt5.disconnect()
            return account_info
        else:
            # Fallback to demo data
            return {
                "balance": 476.29,
                "equity": 469.05,
                "margin": 0.0,
                "free_margin": 469.05,
                "leverage": 50,
                "currency": "EUR"
            }
    except Exception as e:
        return {
            "balance": 476.29,
            "equity": 469.05,
            "margin": 0.0,
            "free_margin": 469.05,
            "leverage": 50,
            "currency": "EUR",
            "error": str(e)
        }


@app.get("/api/trades/recent")
async def get_recent_trades(limit: int = 50):
    """Get recent trades"""
    try:
        trades = db.get_recent_trades(limit=limit)
        
        if trades.empty:
            return []
        
        return trades.to_dict('records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/trades/{symbol}")
async def get_trades_by_symbol(symbol: str, limit: int = 50):
    """Get trades for specific symbol"""
    try:
        trades = db.get_recent_trades(symbol=symbol, limit=limit)
        
        if trades.empty:
            return []
        
        return trades.to_dict('records')
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/performance/{symbol}")
async def get_performance(symbol: str, days: int = 7):
    """Get performance stats for symbol"""
    try:
        stats = db.get_performance_stats(symbol, days=days)
        
        if stats.empty:
            return {
                "symbol": symbol,
                "total_trades": 0,
                "win_rate": 0,
                "profit_factor": 0
            }
        
        return stats.to_dict('records')[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/adaptive-params")
async def get_adaptive_params():
    """Get adaptive parameters for all symbols"""
    try:
        return apm.parameters
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/adaptive-params/{symbol}")
async def get_adaptive_params_symbol(symbol: str):
    """Get adaptive parameters for specific symbol"""
    try:
        params = apm.get_parameters(symbol)
        return params
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/bot/start")
async def start_bot(bot_config: BotConfig):
    """Start trading bot"""
    global bot, bot_thread
    
    try:
        if bot is not None:
            return {
                "status": "already_running",
                "message": "Bot is already running"
            }
        
        # Start bot in background thread
        import threading
        from auto_trader_mt5 import AutoTraderMT5
        
        def run_bot():
            global bot
            try:
                bot = AutoTraderMT5()
                bot.run(duration_hours=bot_config.hours)
            except Exception as e:
                print(f"Bot error: {e}")
            finally:
                bot = None
        
        bot_thread = threading.Thread(target=run_bot, daemon=True)
        bot_thread.start()
        
        return {
            "status": "started",
            "symbols": bot_config.symbols,
            "hours": bot_config.hours
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/bot/stop")
async def stop_bot():
    """Stop trading bot"""
    global bot, bot_thread
    
    try:
        if bot is None:
            return {
                "status": "not_running",
                "message": "Bot is not running"
            }
        
        # Set stop flag (you'd need to implement this in AutoTraderMT5)
        # For now, just set to None
        bot = None
        
        return {
            "status": "stopped"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/bot/status")
async def get_bot_status():
    """Get bot status"""
    return {
        "is_running": bot is not None,
        "status": "running" if bot is not None else "stopped"
    }


@app.post("/api/adaptive-params/update")
async def update_adaptive_params():
    """Manually trigger adaptive parameters update"""
    try:
        apm.update_all_symbols()
        apm.save_to_file()
        
        return {
            "status": "updated",
            "parameters": apm.parameters
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    print("="*80)
    print("🚀 STARTRADE API SERVER")
    print("="*80)
    print("📡 Running on: http://localhost:8000")
    print("📖 Docs: http://localhost:8000/docs")
    print("="*80)
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")

