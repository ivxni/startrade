"""
Settings Router
Handle risk management settings and MT5 connection test
"""

from fastapi import APIRouter, Depends, HTTPException
from auth import get_current_user
from models import User
from schemas import MT5ConnectionRequest, RiskSettingsUpdate, RiskSettingsResponse
import MetaTrader5 as mt5


router = APIRouter(prefix="/api/settings", tags=["Settings"])


@router.post("/test-connection")
async def test_mt5_connection(
    credentials: MT5ConnectionRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Test MT5 connection with provided credentials
    NOTE: Credentials are NOT stored, only tested!
    """
    # Initialize MT5
    if not mt5.initialize():
        raise HTTPException(status_code=500, detail="Failed to initialize MT5")
    
    try:
        # Try to login
        authorized = mt5.login(
            int(credentials.account),
            password=credentials.password,
            server=credentials.server
        )
        
        if not authorized:
            error = mt5.last_error()
            mt5.shutdown()
            raise HTTPException(status_code=401, detail=f"MT5 login failed: {error}")
        
        # Get account info to verify connection
        account_info = mt5.account_info()
        
        if account_info is None:
            mt5.shutdown()
            raise HTTPException(status_code=500, detail="Failed to get account info")
        
        mt5.shutdown()
        
        return {
            "success": True,
            "message": "Connection successful!",
            "account_info": {
                "balance": account_info.balance,
                "equity": account_info.equity,
                "margin": account_info.margin,
                "margin_free": account_info.margin_free,
                "leverage": account_info.leverage
            }
        }
        
    except Exception as e:
        mt5.shutdown()
        raise HTTPException(status_code=500, detail=f"Connection test failed: {str(e)}")


@router.get("/risk", response_model=RiskSettingsResponse)
async def get_risk_settings(current_user: User = Depends(get_current_user)):
    """
    Get current user's risk management settings
    """
    return RiskSettingsResponse(
        max_risk_per_trade=current_user.max_risk_per_trade,
        max_daily_loss=current_user.max_daily_loss,
        max_positions=current_user.max_positions,
        min_confidence=current_user.min_confidence
    )


@router.post("/risk", response_model=RiskSettingsResponse)
async def update_risk_settings(
    settings: RiskSettingsUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    Update user's risk management settings
    These are saved to MongoDB and used by the bot
    """
    # Update user's risk settings
    current_user.max_risk_per_trade = settings.max_risk_per_trade
    current_user.max_daily_loss = settings.max_daily_loss
    current_user.max_positions = settings.max_positions
    current_user.min_confidence = settings.min_confidence
    
    # Save to database
    await current_user.save()
    
    print(f"✅ Risk settings updated for user {current_user.username}:")
    print(f"   - Max Risk per Trade: {settings.max_risk_per_trade}%")
    print(f"   - Max Daily Loss: {settings.max_daily_loss}%")
    print(f"   - Max Positions: {settings.max_positions}")
    print(f"   - Min Confidence: {settings.min_confidence}%")
    
    return RiskSettingsResponse(
        max_risk_per_trade=current_user.max_risk_per_trade,
        max_daily_loss=current_user.max_daily_loss,
        max_positions=current_user.max_positions,
        min_confidence=current_user.min_confidence
    )

