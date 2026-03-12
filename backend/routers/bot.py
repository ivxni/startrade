"""
Bot Control Router
Start/Stop/Status for trading bot
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from routers.auth_mongo import get_current_user
from models import User
from bot_manager import bot_manager
from schemas import BotStartRequest, BotStatusResponse, MT5ConnectionRequest


router = APIRouter(prefix="/api/bot", tags=["Bot"])


@router.get("/status", response_model=BotStatusResponse)
async def get_bot_status(current_user: User = Depends(get_current_user)):
    """
    Get bot status for current user
    """
    status = bot_manager.get_status(current_user)
    
    return BotStatusResponse(
        running=status['running'],
        symbols=status['symbols'],
        message=status['message'],
        hours_remaining=status.get('hours_remaining', 0)
    )


@router.post("/start")
async def start_bot(
    request: BotStartRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Start trading bot for current user
    IMPORTANT: Credentials must be provided in request (from frontend localStorage)
    """
    # Check if credentials are provided
    if not request.mt5_credentials:
        raise HTTPException(
            status_code=400, 
            detail="Please provide MT5 credentials"
        )
    
    # Log selected symbols for debugging
    print(f"🎯 Starting bot with symbols: {request.symbols}")
    
    # Start bot with credentials from frontend
    result = await bot_manager.start_bot(
        user=current_user,
        mt5_credentials=request.mt5_credentials,
        symbols=request.symbols,
        hours=request.hours,
        auto_execute=request.auto_execute
    )
    
    if not result['success']:
        raise HTTPException(status_code=400, detail=result['message'])
    
    return {
        "success": True,
        "message": result['message']
    }


@router.get("/mt5/history")
async def get_bot_mt5_history(
    days: int = Query(7, ge=1, le=90),
    current_user: User = Depends(get_current_user)
):
    """
    Get MT5 trade history from bot's connection
    Works even while bot is running - NO MT5 CONFLICT!
    """
    from bot_manager import bot_manager
    
    result = bot_manager.get_mt5_history(current_user, days)
    
    if not result.get("success"):
        raise HTTPException(status_code=404, detail=result.get("message", "Bot not running"))
    
    return result

@router.get("/logs")
async def get_bot_logs(
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user)
):
    """
    Get bot console logs for live monitoring
    """
    from bot_manager import bot_manager
    
    result = bot_manager.get_bot_logs(current_user, limit)
    
    return result

@router.post("/stop")
async def stop_bot(current_user: User = Depends(get_current_user)):
    """
    Stop trading bot for current user
    """
    result = await bot_manager.stop_bot(current_user)
    
    if not result['success']:
        raise HTTPException(status_code=400, detail=result['message'])
    
    return {
        "success": True,
        "message": result['message']
    }
