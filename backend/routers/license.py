"""
License Router
Activate licenses, check status, generate keys (admin)
"""

from fastapi import APIRouter, Depends, HTTPException, status
from datetime import datetime, timedelta
from routers.auth_mongo import get_current_user, get_current_active_admin
from models.user import User
from models.license import License
from schemas import (
    LicenseActivateRequest,
    LicenseStatusResponse,
    LicenseCreateRequest,
)
import secrets
import string


router = APIRouter(prefix="/api/license", tags=["License"])


@router.get("/test")
async def test_endpoint():
    """Test endpoint - no auth required"""
    return {"status": "ok", "message": "License router is working!"}


def generate_license_key(license_type: str) -> str:
    """Generate a unique license key"""
    # Format: STARTRADE-TYPE-RANDOMCODE
    type_code = license_type.upper()[:4]
    random_code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))
    return f"STARTRADE-{type_code}-{random_code}"


@router.post("/activate")
async def activate_license(
    request: LicenseActivateRequest,
    current_user_dict: dict = Depends(get_current_user)
):
    """
    Activate a license key for current user
    """
    print(f"[LICENSE] Activate request received for key: {request.license_key}")
    print(f"[LICENSE] Current user: {current_user_dict}")
    
    # Get user ID from dict
    user_id = current_user_dict["id"]
    print(f"[LICENSE] User ID: {user_id}")
    
    # Load full user object from database
    try:
        current_user = await User.get(user_id)
        print(f"[LICENSE] User loaded: {current_user}")
        if not current_user:
            print(f"[LICENSE] ERROR: User not found in database")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
    except Exception as e:
        print(f"[LICENSE] ERROR loading user: {e}")
        raise
    
    # Find license
    try:
        print(f"[LICENSE] Searching for license key: {request.license_key.upper()}")
        license_doc = await License.find_one(
            License.license_key == request.license_key.upper()
        )
        print(f"[LICENSE] License found: {license_doc}")
        
        if not license_doc:
            print(f"[LICENSE] ERROR: License key not found in database")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Invalid license key"
            )
    except HTTPException:
        raise
    except Exception as e:
        print(f"[LICENSE] ERROR searching license: {e}")
        raise
    
    if license_doc.is_used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="License key already used"
        )
    
    # Get license tier (use license_tier if available, fallback to license_type)
    license_tier = getattr(license_doc, 'license_tier', None) or getattr(license_doc, 'license_type', None)
    
    # VALIDATION RULES
    # Rule 1: STARTER can only be purchased once
    if license_tier == "starter":
        if current_user.has_purchased_starter:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Starter license can only be purchased once per account"
            )
        
        # Check if user ever had monthly/yearly (starter only for new users)
        if current_user.license_tier in ["monthly", "yearly"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Starter license is only available for new users. You already have a subscription."
            )
    
    # Rule 2: Can't buy STARTER after having MONTHLY or YEARLY
    if license_tier == "starter" and hasattr(current_user, 'has_purchased_starter'):
        if current_user.license_tier in ["monthly", "yearly"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Starter license is only available before purchasing a subscription"
            )
    
    # Mark license as used
    license_doc.is_used = True
    license_doc.used_by_user_id = str(current_user.id)
    license_doc.used_at = datetime.utcnow()
    await license_doc.save()
    
    # Calculate new expiry date
    # If user has active license, extend from expiry date
    # Otherwise start from now
    if hasattr(current_user, 'license_expires_at') and current_user.license_expires_at:
        if current_user.license_expires_at > datetime.utcnow():
            # Extend from current expiry (license still active)
            new_expiry = current_user.license_expires_at + timedelta(days=license_doc.duration_days)
        else:
            # License expired, start from now
            new_expiry = datetime.utcnow() + timedelta(days=license_doc.duration_days)
    else:
        # First license, start from now
        new_expiry = datetime.utcnow() + timedelta(days=license_doc.duration_days)
    
    # Update user object
    current_user.license_active = True
    current_user.license_expires_at = new_expiry
    current_user.license_tier = license_tier
    
    # Mark if this was a starter purchase
    if license_tier == "starter":
        current_user.has_purchased_starter = True
    
    # Legacy compatibility
    current_user.license_type = license_tier
    
    await current_user.save()
    
    days_remaining = (new_expiry - datetime.utcnow()).days
    
    print(f"[LICENSE] License activated successfully!")
    print(f"[LICENSE] Tier: {license_tier}, Days added: {license_doc.duration_days}, Days remaining: {days_remaining}")
    
    return {
        "success": True,
        "message": f"License activated successfully! {license_doc.duration_days} days added.",
        "license_tier": license_tier,
        "expires_at": new_expiry,
        "days_remaining": days_remaining,
    }


@router.get("/status", response_model=LicenseStatusResponse)
async def get_license_status(current_user_dict: dict = Depends(get_current_user)):
    """
    Get current user's license status
    """
    # Load full user object
    current_user = await User.get(current_user_dict["id"])
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    days_remaining = None
    now = datetime.utcnow()
    
    if current_user.license_expires_at:
        days_remaining = (current_user.license_expires_at - now).days
        
        # Update license status if expired
        if days_remaining <= 0:
            current_user.license_active = False
            
            # Check if there's a pending tier change (downgrade)
            if current_user.pending_tier_change and current_user.pending_tier_change.get('new_tier'):
                print(f"[LICENSE] Applying pending tier change: {current_user.license_tier} → {current_user.pending_tier_change['new_tier']}")
                current_user.license_tier = current_user.pending_tier_change['new_tier']
                current_user.pending_tier_change = None  # Clear pending change
            
            await current_user.save()
            days_remaining = 0
    
    # Get license tier (with fallback for legacy)
    license_tier = getattr(current_user, 'license_tier', None) or getattr(current_user, 'license_type', 'none')
    has_purchased_starter = getattr(current_user, 'has_purchased_starter', False)
    
    return LicenseStatusResponse(
        license_active=current_user.license_active,
        license_expires_at=current_user.license_expires_at,
        license_tier=license_tier,
        has_purchased_starter=has_purchased_starter,
        license_type=license_tier,  # Legacy compatibility
        days_remaining=days_remaining,
    )


@router.post("/generate", dependencies=[Depends(get_current_active_admin)])
async def generate_license_keys(request: LicenseCreateRequest):
    """
    ADMIN ONLY: Generate new license keys
    """
    generated_keys = []
    
    for _ in range(request.count):
        key = generate_license_key(request.license_tier)
        
        license_doc = License(
            license_key=key,
            duration_days=request.duration_days,
            license_tier=request.license_tier,
            license_type=request.license_tier,  # Legacy compatibility
            price=request.price,
        )
        
        await license_doc.insert()
        generated_keys.append(key)
    
    return {
        "success": True,
        "count": len(generated_keys),
        "license_tier": request.license_tier,
        "duration_days": request.duration_days,
        "keys": generated_keys,
    }


@router.get("/list", dependencies=[Depends(get_current_active_admin)])
async def list_all_licenses(
    used: bool = None,
    skip: int = 0,
    limit: int = 100
):
    """
    ADMIN ONLY: List all license keys
    """
    query = {}
    if used is not None:
        query["is_used"] = used
    
    licenses = await License.find(query).skip(skip).limit(limit).to_list()
    
    return {
        "count": len(licenses),
        "licenses": [
            {
                "license_key": lic.license_key,
                "license_type": lic.license_type,
                "duration_days": lic.duration_days,
                "is_used": lic.is_used,
                "created_at": lic.created_at,
                "used_at": lic.used_at,
            }
            for lic in licenses
        ]
    }

