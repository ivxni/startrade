"""
Account & Settings Router
MT5 account info, settings management
"""

from fastapi import APIRouter, Depends, HTTPException
from routers.auth_mongo import get_current_user
from models.user import User
from schemas import (
    AccountInfoResponse,
    MT5ConnectionRequest,
    RiskSettingsUpdate,
    RiskSettingsResponse,
)

# MT5 is optional (only works on Windows)
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    print("⚠️ MetaTrader5 not available (not on Windows). MT5 endpoints will be disabled.")


router = APIRouter(prefix="/api", tags=["Account"])


@router.post("/account", response_model=AccountInfoResponse)
async def get_account_info(
    credentials: MT5ConnectionRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Get MT5 account information
    IMPORTANT: Credentials are sent from frontend (localStorage), never stored in DB!
    NOTE: This endpoint only works on Windows (where MT5 is installed)
    """
    if not MT5_AVAILABLE:
        raise HTTPException(status_code=503, detail="MT5 not available on this server. Use Windows client.")
    
    # Initialize MT5
    if not mt5.initialize():
        raise HTTPException(status_code=500, detail="Failed to initialize MT5")
    
    try:
        # Login to MT5 with credentials from frontend
        authorized = mt5.login(
            int(credentials.account),
            password=credentials.password,
            server=credentials.server
        )
        
        if not authorized:
            mt5.shutdown()
            raise HTTPException(status_code=401, detail="Failed to login to MT5. Check your credentials.")
        
        # Get account info
        account_info = mt5.account_info()
        
        if account_info is None:
            mt5.shutdown()
            raise HTTPException(status_code=500, detail="Failed to get account info")
        
        response = AccountInfoResponse(
            balance=account_info.balance,
            equity=account_info.equity,
            margin=account_info.margin,
            free_margin=account_info.margin_free,
            leverage=account_info.leverage,
            currency=account_info.currency,
            profit=account_info.profit,
        )
        
        return response
        
    finally:
        mt5.shutdown()


@router.post("/settings/test-connection")
async def test_mt5_connection(
    credentials: MT5ConnectionRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Test MT5 connection with provided credentials
    IMPORTANT: Credentials come from frontend, are not stored!
    NOTE: This endpoint only works on Windows (where MT5 is installed)
    """
    if not MT5_AVAILABLE:
        raise HTTPException(status_code=503, detail="MT5 not available on this server. Use Windows client.")
    
    print(f"[TEST CONNECTION] Received credentials: account={credentials.account}, server={credentials.server}")
    
    if not credentials.account or not credentials.password:
        raise HTTPException(status_code=400, detail="Please provide MT5 credentials")
    
    if not mt5.initialize():
        return {"success": False, "message": "Failed to initialize MT5. Please ensure MetaTrader 5 is installed."}
    
    try:
        authorized = mt5.login(
            int(credentials.account),
            password=credentials.password,
            server=credentials.server
        )
        
        if not authorized:
            error = mt5.last_error()
            return {"success": False, "message": f"Invalid credentials or server. Error: {error}"}
        
        # Get account info to confirm connection
        account_info = mt5.account_info()
        return {
            "success": True, 
            "message": "Connection successful",
            "account_number": account_info.login if account_info else None,
            "server": account_info.server if account_info else None
        }
        
    except Exception as e:
        return {"success": False, "message": f"Connection error: {str(e)}"}
    finally:
        mt5.shutdown()


@router.post("/settings/risk", response_model=RiskSettingsResponse)
async def update_risk_settings(
    settings: RiskSettingsUpdate,
    current_user = Depends(get_current_user)
):
    """
    Update risk management settings
    
    RESTRICTION: STARTER users cannot change risk settings (locked to defaults)
    """
    # Get user from MongoDB
    user = await User.get(current_user["id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Check license tier - STARTER users cannot change risk settings
    license_tier = getattr(user, 'license_tier', 'none')
    if license_tier == 'starter':
        raise HTTPException(
            status_code=403,
            detail="Risk management settings are locked for Starter license. Upgrade to Monthly or Yearly to customize settings."
        )
    
    user.max_risk_per_trade = settings.max_risk_per_trade
    user.max_daily_loss = settings.max_daily_loss
    user.max_positions = settings.max_positions
    user.min_confidence = settings.min_confidence
    
    await user.save()
    
    return RiskSettingsResponse(
        max_risk_per_trade=user.max_risk_per_trade,
        max_daily_loss=user.max_daily_loss,
        max_positions=user.max_positions,
        min_confidence=user.min_confidence,
    )


@router.get("/settings/risk", response_model=RiskSettingsResponse)
async def get_risk_settings(current_user = Depends(get_current_user)):
    """
    Get risk management settings
    """
    # Get user from MongoDB
    user = await User.get(current_user["id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return RiskSettingsResponse(
        max_risk_per_trade=user.max_risk_per_trade,
        max_daily_loss=user.max_daily_loss,
        max_positions=user.max_positions,
        min_confidence=user.min_confidence,
    )

