"""
Trade Model for MongoDB
"""

from beanie import Document, PydanticObjectId
from pydantic import Field
from typing import Optional
from datetime import datetime


class Trade(Document):
    """Trade document for MongoDB"""
    
    user_id: PydanticObjectId = Field(..., index=True)
    
    # Trade Info
    symbol: str = Field(..., index=True)
    direction: str  # BUY or SELL
    entry_price: float
    exit_price: Optional[float] = None
    lot_size: float
    
    # P&L
    profit_loss: Optional[float] = None
    profit_loss_pct: Optional[float] = None
    
    # Risk Management
    stop_loss: float
    take_profit: float
    
    # Status
    status: str = Field(default="OPEN", index=True)  # OPEN, CLOSED
    
    # Timestamps
    timestamp: datetime = Field(default_factory=datetime.utcnow, index=True)
    closed_at: Optional[datetime] = None
    
    # Model Info
    model_confidence: Optional[float] = None
    model_version: Optional[str] = None
    
    # MT5 Info
    mt5_ticket: Optional[int] = None
    
    class Settings:
        name = "trades"
        indexes = [
            "user_id",
            "symbol",
            "status",
            "timestamp",
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "EURUSD",
                "direction": "BUY",
                "entry_price": 1.0950,
                "lot_size": 0.01,
                "stop_loss": 1.0900,
                "take_profit": 1.1000,
                "status": "OPEN",
            }
        }

