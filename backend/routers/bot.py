"""
Bot Control Router
Start/Stop bot, get status
"""

from fastapi import APIRouter, Depends
from typing import Dict
from auth import get_current_user
from models.user import User
from schemas import BotStartRequest, BotStatusResponse, AdaptiveParamsResponse


router = APIRouter(prefix="/api", tags=["Bot Control"])


# Global bot state (in production, use Redis or database)
bot_state = {
    "is_running": False,
    "started_at": None,
    "active_symbols": [],
    "hours_remaining": None,
}


@router.get("/bot/status", response_model=BotStatusResponse)
async def get_bot_status(current_user: User = Depends(get_current_user)):
    """
    Get bot status
    """
    return BotStatusResponse(
        is_running=bot_state["is_running"],
        started_at=bot_state["started_at"],
        active_symbols=bot_state["active_symbols"],
        hours_remaining=bot_state["hours_remaining"],
    )


@router.post("/bot/start")
async def start_bot(
    config: BotStartRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Start trading bot
    
    NOTE: This is a simplified implementation.
    In production, you would:
    1. Start the auto_trader_mt5.py script as a subprocess
    2. Use a task queue (Celery, RQ) for background jobs
    3. Store bot state in Redis/DB for persistence
    """
    from datetime import datetime
    
    if bot_state["is_running"]:
        return {"status": "already_running", "message": "Bot is already running"}
    
    # Update bot state
    bot_state["is_running"] = True
    bot_state["started_at"] = datetime.utcnow()
    bot_state["active_symbols"] = config.symbols
    bot_state["hours_remaining"] = config.hours
    
    # TODO: Actually start the trading bot subprocess here
    # subprocess.Popen(['python', 'auto_trader_mt5.py', ...])
    
    return {
        "status": "started",
        "message": f"Bot started with symbols: {', '.join(config.symbols)}",
        "symbols": config.symbols,
        "hours": config.hours,
    }


@router.post("/bot/stop")
async def stop_bot(current_user: User = Depends(get_current_user)):
    """
    Stop trading bot
    """
    if not bot_state["is_running"]:
        return {"status": "not_running", "message": "Bot is not running"}
    
    # Update bot state
    bot_state["is_running"] = False
    bot_state["started_at"] = None
    bot_state["active_symbols"] = []
    bot_state["hours_remaining"] = None
    
    # TODO: Actually stop the trading bot subprocess here
    
    return {"status": "stopped", "message": "Bot stopped successfully"}


@router.get("/adaptive-params", response_model=Dict[str, AdaptiveParamsResponse])
async def get_adaptive_params(current_user: User = Depends(get_current_user)):
    """
    Get adaptive parameters for all symbols
    
    NOTE: This returns hardcoded/default values for MVP.
    In production, load these from adaptive_parameters.json
    """
    symbols = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "AUDUSD"]
    
    params = {}
    for symbol in symbols:
        params[symbol] = AdaptiveParamsResponse(
            min_confidence=0.45,
            position_size_multiplier=1.0,
            max_risk_pct=0.75,
            enabled=True,
        )
    
    return params


@router.post("/adaptive-params/update")
async def update_adaptive_params(current_user: User = Depends(get_current_user)):
    """
    Manually update adaptive parameters
    
    NOTE: This is a placeholder for MVP.
    In production, this would trigger the adaptive learning update.
    """
    return {
        "status": "success",
        "message": "Adaptive parameters updated successfully"
    }

