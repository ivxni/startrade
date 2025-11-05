"""
Performance Router
Get trading performance statistics
"""

from fastapi import APIRouter, Depends, Query
from datetime import datetime, timedelta
from routers.auth_mongo import get_current_user
from models.user import User
from models.trade import Trade
from schemas import PerformanceStatsResponse


router = APIRouter(prefix="/api/performance", tags=["Performance"])


@router.get("/{symbol}", response_model=PerformanceStatsResponse)
async def get_performance_stats(
    symbol: str,
    days: int = Query(7, ge=1, le=365),
    current_user: User = Depends(get_current_user)
):
    """
    Get performance statistics for a symbol
    """
    # Calculate date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Get trades for symbol in date range
    trades = await Trade.find(
        Trade.user_id == current_user["id"],
        Trade.symbol == symbol.upper(),
        Trade.status == "CLOSED",
        Trade.timestamp >= start_date,
        Trade.timestamp <= end_date
    ).to_list()
    
    if not trades:
        # Return zeros if no trades
        return PerformanceStatsResponse(
            symbol=symbol.upper(),
            total_trades=0,
            winning_trades=0,
            losing_trades=0,
            win_rate=0.0,
            profit_factor=0.0,
            total_profit=0.0,
            total_loss=0.0,
            net_profit=0.0,
            avg_win=0.0,
            avg_loss=0.0,
            largest_win=0.0,
            largest_loss=0.0,
        )
    
    # Calculate statistics
    winning_trades = [t for t in trades if t.profit_loss and t.profit_loss > 0]
    losing_trades = [t for t in trades if t.profit_loss and t.profit_loss <= 0]
    
    total_profit = sum(t.profit_loss for t in winning_trades)
    total_loss = abs(sum(t.profit_loss for t in losing_trades))
    net_profit = sum(t.profit_loss for t in trades if t.profit_loss)
    
    win_rate = (len(winning_trades) / len(trades)) * 100 if trades else 0
    profit_factor = total_profit / total_loss if total_loss > 0 else 0
    
    avg_win = total_profit / len(winning_trades) if winning_trades else 0
    avg_loss = total_loss / len(losing_trades) if losing_trades else 0
    
    largest_win = max((t.profit_loss for t in winning_trades), default=0)
    largest_loss = min((t.profit_loss for t in losing_trades), default=0)
    
    return PerformanceStatsResponse(
        symbol=symbol.upper(),
        total_trades=len(trades),
        winning_trades=len(winning_trades),
        losing_trades=len(losing_trades),
        win_rate=win_rate,
        profit_factor=profit_factor,
        total_profit=total_profit,
        total_loss=total_loss,
        net_profit=net_profit,
        avg_win=avg_win,
        avg_loss=avg_loss,
        largest_win=largest_win,
        largest_loss=largest_loss,
    )

