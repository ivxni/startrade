"""
Trades Router
Get trades history
"""

from fastapi import APIRouter, Depends, Query
from typing import List
from auth import get_current_user
from models.user import User
from models.trade import Trade
from schemas import TradeResponse


router = APIRouter(prefix="/api/trades", tags=["Trades"])


@router.get("/recent", response_model=List[TradeResponse])
async def get_recent_trades(
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user)
):
    """
    Get recent trades for current user
    """
    trades = await Trade.find(
        Trade.user_id == current_user.id
    ).sort(-Trade.timestamp).limit(limit).to_list()
    
    return [
        TradeResponse(
            id=str(trade.id),
            symbol=trade.symbol,
            direction=trade.direction,
            entry_price=trade.entry_price,
            exit_price=trade.exit_price,
            lot_size=trade.lot_size,
            profit_loss=trade.profit_loss,
            stop_loss=trade.stop_loss,
            take_profit=trade.take_profit,
            status=trade.status,
            timestamp=trade.timestamp,
            closed_at=trade.closed_at,
            model_confidence=trade.model_confidence,
        )
        for trade in trades
    ]


@router.get("/{symbol}", response_model=List[TradeResponse])
async def get_trades_by_symbol(
    symbol: str,
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user)
):
    """
    Get trades for specific symbol
    """
    trades = await Trade.find(
        Trade.user_id == current_user.id,
        Trade.symbol == symbol.upper()
    ).sort(-Trade.timestamp).limit(limit).to_list()
    
    return [
        TradeResponse(
            id=str(trade.id),
            symbol=trade.symbol,
            direction=trade.direction,
            entry_price=trade.entry_price,
            exit_price=trade.exit_price,
            lot_size=trade.lot_size,
            profit_loss=trade.profit_loss,
            stop_loss=trade.stop_loss,
            take_profit=trade.take_profit,
            status=trade.status,
            timestamp=trade.timestamp,
            closed_at=trade.closed_at,
            model_confidence=trade.model_confidence,
        )
        for trade in trades
    ]

