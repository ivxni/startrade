"""
Account & Settings Router
MT5 account info, settings management
"""

from fastapi import APIRouter, Depends, HTTPException
import MetaTrader5 as mt5
from auth import get_current_user
from models.user import User
from schemas import (
    AccountInfoResponse,
    MT5SettingsUpdate,
    MT5SettingsResponse,
    RiskSettingsUpdate,
    RiskSettingsResponse,
)


router = APIRouter(prefix="/api", tags=["Account"])


@router.get("/account", response_model=AccountInfoResponse)
async def get_account_info(current_user: User = Depends(get_current_user)):
    """
    Get MT5 account information
    """
    # Check if user has MT5 credentials
    if not current_user.mt5_account or not current_user.mt5_password:
        raise HTTPException(status_code=400, detail="MT5 credentials not configured")
    
    # Initialize MT5
    if not mt5.initialize():
        raise HTTPException(status_code=500, detail="Failed to initialize MT5")
    
    try:
        # Login to MT5
        authorized = mt5.login(
            int(current_user.mt5_account),
            password=current_user.mt5_password,
            server=current_user.mt5_server
        )
        
        if not authorized:
            mt5.shutdown()
            raise HTTPException(status_code=401, detail="Failed to login to MT5")
        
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


@router.post("/settings/mt5", response_model=MT5SettingsResponse)
async def update_mt5_settings(
    settings: MT5SettingsUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    Update MT5 connection settings
    """
    # Update user MT5 settings
    current_user.mt5_account = settings.mt5_account
    current_user.mt5_server = settings.mt5_server
    current_user.mt5_password = settings.mt5_password  # TODO: Encrypt in production!
    
    await current_user.save()
    
    return MT5SettingsResponse(
        mt5_account=current_user.mt5_account,
        mt5_server=current_user.mt5_server,
        has_password=bool(current_user.mt5_password),
    )


@router.get("/settings/mt5", response_model=MT5SettingsResponse)
async def get_mt5_settings(current_user: User = Depends(get_current_user)):
    """
    Get MT5 connection settings
    """
    return MT5SettingsResponse(
        mt5_account=current_user.mt5_account,
        mt5_server=current_user.mt5_server,
        has_password=bool(current_user.mt5_password),
    )


@router.post("/settings/test-connection")
async def test_mt5_connection(
    settings: MT5SettingsUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    Test MT5 connection with provided credentials
    """
    if not settings.mt5_account or not settings.mt5_password:
        raise HTTPException(status_code=400, detail="Please provide MT5 credentials")
    
    if not mt5.initialize():
        return {"success": False, "message": "Failed to initialize MT5. Please ensure MetaTrader 5 is installed."}
    
    try:
        authorized = mt5.login(
            int(settings.mt5_account),
            password=settings.mt5_password,
            server=settings.mt5_server
        )
        
        if not authorized:
            error = mt5.last_error()
            return {"success": False, "message": f"Invalid credentials or server. Error: {error}"}
        
        return {"success": True, "message": "Connection successful"}
        
    except Exception as e:
        return {"success": False, "message": f"Connection error: {str(e)}"}
    finally:
        mt5.shutdown()


@router.post("/settings/risk", response_model=RiskSettingsResponse)
async def update_risk_settings(
    settings: RiskSettingsUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    Update risk management settings
    """
    current_user.max_risk_per_trade = settings.max_risk_per_trade
    current_user.max_daily_loss = settings.max_daily_loss
    current_user.max_positions = settings.max_positions
    current_user.min_confidence = settings.min_confidence
    
    await current_user.save()
    
    return RiskSettingsResponse(
        max_risk_per_trade=current_user.max_risk_per_trade,
        max_daily_loss=current_user.max_daily_loss,
        max_positions=current_user.max_positions,
        min_confidence=current_user.min_confidence,
    )


@router.get("/settings/risk", response_model=RiskSettingsResponse)
async def get_risk_settings(current_user: User = Depends(get_current_user)):
    """
    Get risk management settings
    """
    return RiskSettingsResponse(
        max_risk_per_trade=current_user.max_risk_per_trade,
        max_daily_loss=current_user.max_daily_loss,
        max_positions=current_user.max_positions,
        min_confidence=current_user.min_confidence,
    )

