"""
Trades Router
Get trades history from database AND MT5
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from typing import List
from datetime import datetime, timedelta

from routers.auth_mongo import get_current_user
from models.user import User
from models.trade import Trade
from schemas import TradeResponse, MT5ConnectionRequest

# MT5 is optional (only works on Windows)
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    print("⚠️ MetaTrader5 not available (not on Windows). MT5 history endpoints will be disabled.")


router = APIRouter(prefix="/api/trades", tags=["Trades"])


@router.get("/recent", response_model=List[TradeResponse])
async def get_recent_trades(
    limit: int = Query(50, ge=1, le=200),
    current_user = Depends(get_current_user)
):
    """
    Get recent trades for current user
    """
    from beanie import PydanticObjectId
    trades = await Trade.find(
        Trade.user_id == PydanticObjectId(current_user["id"])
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
    current_user = Depends(get_current_user)
):
    """
    Get trades for specific symbol
    """
    from beanie import PydanticObjectId
    trades = await Trade.find(
        Trade.user_id == PydanticObjectId(current_user["id"]),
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


@router.get("/recent/dashboard")
async def get_recent_trades_for_dashboard(
    limit: int = Query(100, ge=1, le=500),
    current_user = Depends(get_current_user)
):
    """
    Get recent trades from MongoDB for Dashboard (bot trades + updated from MT5)
    This is MUCH FASTER and works even when bot is running!
    Returns MT5-compatible format for frontend display
    """
    from models import Trade
    from beanie import PydanticObjectId
    
    # Get recent trades from MongoDB
    trades = await Trade.find(
        Trade.user_id == PydanticObjectId(str(current_user["id"]))
    ).sort("-timestamp").limit(limit).to_list()
    
    # Convert to dict format for frontend
    trades_list = []
    for trade in trades:
        trades_list.append({
            "ticket": trade.mt5_ticket or 0,
            "order": trade.mt5_ticket or 0,
            "symbol": trade.symbol,
            "direction": trade.direction,
            "volume": trade.lot_size,  # Use lot_size from database
            "price": trade.entry_price,
            "profit": trade.profit_loss or 0.0,
            "commission": 0,
            "swap": 0,
            "timestamp": trade.timestamp.isoformat() if trade.timestamp else "",
            "comment": f"AI Bot {int(trade.model_confidence * 100)}%" if trade.model_confidence else "AI Bot",
            "entry_type": "EXIT" if trade.status == "CLOSED" else "ENTRY",
            "status": trade.status
        })
    
    return {
        "success": True,
        "total_trades": len(trades_list),
        "trades": trades_list
    }

@router.post("/mt5/history")
async def get_mt5_trade_history(
    credentials: MT5ConnectionRequest,
    days: int = Query(7, ge=1, le=90),
    current_user = Depends(get_current_user)
):
    """
    Get trade history directly from MT5 account (last N days)
    Works for ALL trades, not just bot trades!
    NOTE: Credentials come from frontend (localStorage), not stored in DB!
    WARNING: This endpoint may fail if bot is running (MT5 connection conflict)!
    NOTE: This endpoint only works on Windows (where MT5 is installed)
    """
    if not MT5_AVAILABLE:
        raise HTTPException(status_code=503, detail="MT5 not available on this server. Use Windows client.")
    
    if not credentials.account or not credentials.password:
        raise HTTPException(status_code=400, detail="MT5 credentials required")
    
    # Initialize MT5 (shutdown first to ensure clean state)
    mt5.shutdown()  # Clean any existing connections
    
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
            mt5.shutdown()
            raise HTTPException(status_code=401, detail=f"MT5 login failed: {error}")
        
        # Get deals history (CLOSED trades) + OPEN positions
        # MT5 uses server time, not UTC!
        # Add 1 day to end date to ensure we catch all recent trades (timezone issues)
        from_date = datetime.now() - timedelta(days=days)
        to_date = datetime.now() + timedelta(days=1)
        
        # Fetch closed deals and open positions (silent)
        deals = mt5.history_deals_get(from_date, to_date)
        positions = mt5.positions_get()
        
        # Convert to list of dicts
        trades_list = []
        
        # First, add OPEN positions
        if positions:
            for pos in positions:
                pos_time = datetime.fromtimestamp(pos.time)
                trades_list.append({
                    "ticket": pos.ticket,
                    "order": pos.ticket,
                    "symbol": pos.symbol,
                    "direction": "BUY" if pos.type == mt5.POSITION_TYPE_BUY else "SELL",
                    "volume": pos.volume,
                    "price": pos.price_open,
                    "profit": pos.profit,
                    "commission": 0,
                    "swap": pos.swap,
                    "timestamp": pos_time.isoformat(),
                    "comment": pos.comment,
                    "entry_type": "ENTRY"  # Open positions are always ENTRY
                })
        
        # Then add CLOSED deals
        if deals:
            for deal in deals:
                # Only show entry/exit deals (not balance operations)
                if deal.entry == mt5.DEAL_ENTRY_IN or deal.entry == mt5.DEAL_ENTRY_OUT:
                    deal_time = datetime.fromtimestamp(deal.time)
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
                        "timestamp": deal_time.isoformat(),  # ISO format for frontend
                        "comment": deal.comment,
                        "entry_type": "ENTRY" if deal.entry == mt5.DEAL_ENTRY_IN else "EXIT"
                    })
        
        # CRITICAL: Remove duplicates based on order ID + entry_type
        # MT5 creates multiple deals per order, we want only 1 entry per trade
        seen_trades = set()
        unique_trades = []
        
        for trade in trades_list:
            # Create unique key: order_id + entry_type
            trade_key = (trade["order"], trade["entry_type"])
            
            if trade_key not in seen_trades:
                seen_trades.add(trade_key)
                unique_trades.append(trade)
        
        # Sort by timestamp (newest first)
        unique_trades.sort(key=lambda x: x["timestamp"], reverse=True)
        
        # Limit to most recent 100 trades for performance
        unique_trades = unique_trades[:100]
        
        return {
            "success": True,
            "total_trades": len(unique_trades),
            "days": days,
            "trades": unique_trades
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching MT5 history: {str(e)}")
    finally:
        mt5.shutdown()

