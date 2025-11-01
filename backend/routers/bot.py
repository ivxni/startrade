"""
Bot Control Router
Start/Stop/Status for trading bot
"""

from fastapi import APIRouter, Depends, HTTPException
from auth import get_current_user
from models import User
from bot_manager import bot_manager
from schemas import BotStartRequest, BotStatusResponse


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
        message=status['message']
    )


@router.post("/start")
async def start_bot(
    request: BotStartRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Start trading bot for current user
    """
    # Check if user has MT5 credentials
    if not current_user.mt5_account or not current_user.mt5_password:
        raise HTTPException(
            status_code=400, 
            detail="Please configure MT5 credentials in Settings first"
        )
    
    # Start bot
    result = await bot_manager.start_bot(current_user)
    
    if not result['success']:
        raise HTTPException(status_code=400, detail=result['message'])
    
    return {
        "success": True,
        "message": result['message']
    }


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
