"""
Trades Router
Get trades history from database AND MT5
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from typing import List
from datetime import datetime, timedelta
import MetaTrader5 as mt5

from auth import get_current_user
from models.user import User
from models.trade import Trade
from schemas import TradeResponse, MT5ConnectionRequest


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


@router.post("/mt5/history")
async def get_mt5_trade_history(
    credentials: MT5ConnectionRequest,
    days: int = Query(7, ge=1, le=90),
    current_user: User = Depends(get_current_user)
):
    """
    Get trade history directly from MT5 account (last N days)
    Works for ALL trades, not just bot trades!
    NOTE: Credentials come from frontend (localStorage), not stored in DB!
    """
    if not credentials.account or not credentials.password:
        raise HTTPException(status_code=400, detail="MT5 credentials required")
    
    # Initialize MT5
    if not mt5.initialize():
        raise HTTPException(status_code=500, detail="Failed to initialize MT5")
    
    try:
        # Login to MT5
        authorized = mt5.login(
            int(credentials.account),
            password=credentials.password,
            server=credentials.server
        )
        
        if not authorized:
            error = mt5.last_error()
            raise HTTPException(status_code=401, detail=f"MT5 login failed: {error}")
        
        # Get deals history (closed positions)
        from_date = datetime.now() - timedelta(days=days)
        deals = mt5.history_deals_get(from_date, datetime.now())
        
        if deals is None:
            return []
        
        # Convert to list of dicts
        trades_list = []
        for deal in deals:
            # Only show entry/exit deals (not balance operations)
            if deal.entry == mt5.DEAL_ENTRY_IN or deal.entry == mt5.DEAL_ENTRY_OUT:
                trades_list.append({
                    "ticket": deal.ticket,
                    "order": deal.order,
                    "symbol": deal.symbol,
                    "direction": "BUY" if deal.type == mt5.DEAL_TYPE_BUY else "SELL",
                    "volume": deal.volume,
                    "price": deal.price,
                    "profit": deal.profit,
                    "commission": deal.commission,
                    "swap": deal.swap,
                    "timestamp": datetime.fromtimestamp(deal.time),
                    "comment": deal.comment,
                    "entry_type": "ENTRY" if deal.entry == mt5.DEAL_ENTRY_IN else "EXIT"
                })
        
        # Sort by timestamp (newest first)
        trades_list.sort(key=lambda x: x["timestamp"], reverse=True)
        
        return {
            "success": True,
            "total_trades": len(trades_list),
            "days": days,
            "trades": trades_list
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching MT5 history: {str(e)}")
    finally:
        mt5.shutdown()

