"""
Pydantic Schemas for Request/Response
"""

from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime


# ============ Auth Schemas ============

class UserRegister(BaseModel):
    """User registration request"""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None


class UserLogin(BaseModel):
    """User login request"""
    username: str
    password: str


class Token(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """User response (without password)"""
    id: str
    email: str
    username: str
    full_name: Optional[str]
    is_active: bool
    is_admin: bool
    created_at: datetime
    license_active: bool
    license_expires_at: Optional[datetime]
    license_type: str


# ============ MT5 Connection Schemas ============
# MT5 Credentials are NEVER stored in database!
# They are sent from frontend (localStorage) for each API call

class MT5ConnectionRequest(BaseModel):
    """MT5 connection credentials (sent from frontend, not stored in DB)"""
    account: str = Field(..., min_length=1, description="MT5 account number")
    server: str = Field(..., min_length=1, description="MT5 server name")
    password: str = Field(..., min_length=1, description="MT5 account password")


# ============ Risk Settings Schemas ============

class RiskSettingsUpdate(BaseModel):
    """Update risk management settings"""
    max_risk_per_trade: float = Field(..., ge=0.25, le=10.0)
    max_daily_loss: float = Field(..., ge=1.0, le=50.0)
    max_positions: int = Field(..., ge=1, le=20)
    min_confidence: float = Field(..., ge=10.0, le=90.0)


class RiskSettingsResponse(BaseModel):
    """Risk settings response"""
    max_risk_per_trade: float
    max_daily_loss: float
    max_positions: int
    min_confidence: float


# ============ Account Schemas ============

class AccountInfoResponse(BaseModel):
    """MT5 account info response"""
    balance: float
    equity: float
    margin: float
    free_margin: float
    leverage: int
    currency: str
    profit: float


# ============ Trade Schemas ============

class TradeResponse(BaseModel):
    """Trade response"""
    id: str
    symbol: str
    direction: str
    entry_price: float
    exit_price: Optional[float]
    lot_size: float
    profit_loss: Optional[float]
    stop_loss: float
    take_profit: float
    status: str
    timestamp: datetime
    closed_at: Optional[datetime]
    model_confidence: Optional[float]


# ============ Performance Schemas ============

class PerformanceStatsResponse(BaseModel):
    """Performance statistics response"""
    symbol: str
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    profit_factor: float
    total_profit: float
    total_loss: float
    net_profit: float
    avg_win: float
    avg_loss: float
    largest_win: float
    largest_loss: float


# ============ Bot Control Schemas ============
# Bot now receives MT5 credentials from frontend for each session

class BotStartRequest(BaseModel):
    """Start bot request"""
    mt5_credentials: MT5ConnectionRequest  # NEW: Credentials from frontend
    symbols: Optional[List[str]] = None
    hours: Optional[int] = None
    auto_execute: bool = True  # NEW: Auto-trade or signals only


class BotStatusResponse(BaseModel):
    """Bot status response"""
    running: bool
    symbols: List[str]
    message: str
    hours_remaining: Optional[float]


# ============ Adaptive Parameters Schemas ============

class AdaptiveParamsResponse(BaseModel):
    """Adaptive parameters for a symbol"""
    min_confidence: float
    position_size_multiplier: float
    max_risk_pct: float
    enabled: bool


# ============ License Schemas ============

class LicenseActivateRequest(BaseModel):
    """Activate license key request"""
    license_key: str = Field(..., min_length=10)


class LicenseStatusResponse(BaseModel):
    """License status response"""
    license_active: bool
    license_expires_at: Optional[datetime]
    license_tier: str  # "none", "starter", "monthly", "yearly"
    has_purchased_starter: bool  # Track if user can still buy starter
    days_remaining: Optional[int]
    
    # Legacy compatibility
    license_type: Optional[str] = None


class LicenseCreateRequest(BaseModel):
    """Admin: Create new license keys"""
    count: int = Field(..., ge=1, le=100)
    duration_days: int = Field(..., ge=1)
    license_tier: str  # "starter", "monthly", "yearly"
    price: float = 0.0
    
    # Legacy compatibility
    license_type: Optional[str] = None

