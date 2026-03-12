"""
Settings Router
Handle risk management settings and MT5 connection test
"""

from fastapi import APIRouter, Depends, HTTPException
from routers.auth_mongo import get_current_user
from models.user import User
from schemas import MT5ConnectionRequest, RiskSettingsUpdate, RiskSettingsResponse
from datetime import datetime

# MT5 is optional (only works on Windows)
try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    print("⚠️ MetaTrader5 not available (not on Windows). MT5 connection test will be disabled.")


router = APIRouter(prefix="/api/settings", tags=["Settings"])


@router.post("/test-connection")
async def test_mt5_connection(
    credentials: MT5ConnectionRequest,
    current_user = Depends(get_current_user)
):
    """
    Test MT5 connection with provided credentials
    NOTE: Credentials are NOT stored, only tested!
    NOTE: This endpoint only works on Windows (where MT5 is installed)
    """
    if not MT5_AVAILABLE:
        raise HTTPException(status_code=503, detail="MT5 not available on this server. Use Windows client.")
    
    print(f"[MT5] Testing connection for user: {current_user['username']}")
    print(f"[MT5] Account: {credentials.account}, Server: {credentials.server}")
    
    # Initialize MT5
    if not mt5.initialize():
        error = mt5.last_error()
        print(f"[MT5] ERROR: Failed to initialize MT5: {error}")
        raise HTTPException(status_code=500, detail=f"Failed to initialize MT5: {error}")
    
    print("[MT5] MT5 initialized successfully")
    
    try:
        # Try to login
        print(f"[MT5] Attempting login...")
        authorized = mt5.login(
            int(credentials.account),
            password=credentials.password,
            server=credentials.server
        )
        
        if not authorized:
            error = mt5.last_error()
            print(f"[MT5] ERROR: Login failed: {error}")
            mt5.shutdown()
            raise HTTPException(status_code=401, detail=f"MT5 login failed: {error}")
        
        print("[MT5] Login successful!")
        
        # Get account info to verify connection
        account_info = mt5.account_info()
        
        if account_info is None:
            error = mt5.last_error()
            print(f"[MT5] ERROR: Failed to get account info: {error}")
            mt5.shutdown()
            raise HTTPException(status_code=500, detail=f"Failed to get account info: {error}")
        
        print(f"[MT5] Account info retrieved: Balance={account_info.balance}, Equity={account_info.equity}")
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
        
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        print(f"[MT5] ERROR: Unexpected exception: {str(e)}")
        mt5.shutdown()
        raise HTTPException(status_code=500, detail=f"Connection test failed: {str(e)}")


@router.get("/risk", response_model=RiskSettingsResponse)
async def get_risk_settings(current_user = Depends(get_current_user)):
    """
    Get current user's risk management settings
    """
    # Get user from MongoDB
    user = await User.get(current_user["id"])
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return RiskSettingsResponse(
        max_risk_per_trade=user.max_risk_per_trade,
        max_daily_loss=user.max_daily_loss,
        max_positions=user.max_positions,
        min_confidence=user.min_confidence
    )


@router.post("/risk", response_model=RiskSettingsResponse)
async def update_risk_settings(
    settings: RiskSettingsUpdate,
    current_user = Depends(get_current_user)
):
    """
    Update user's risk management settings
    These are saved to MongoDB and used by the bot
    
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
    
    # Update user's risk settings
    user.max_risk_per_trade = settings.max_risk_per_trade
    user.max_daily_loss = settings.max_daily_loss
    user.max_positions = settings.max_positions
    user.min_confidence = settings.min_confidence
    user.updated_at = datetime.now()
    
    # Save to database
    await user.save()
    
    print(f"✅ Risk settings updated for user {user.username}:")
    print(f"   - Max Risk per Trade: {settings.max_risk_per_trade}%")
    print(f"   - Max Daily Loss: {settings.max_daily_loss}%")
    print(f"   - Max Positions: {settings.max_positions}")
    print(f"   - Min Confidence: {settings.min_confidence}%")
    
    return RiskSettingsResponse(
        max_risk_per_trade=user.max_risk_per_trade,
        max_daily_loss=user.max_daily_loss,
        max_positions=user.max_positions,
        min_confidence=user.min_confidence
    )

