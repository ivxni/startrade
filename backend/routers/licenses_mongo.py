"""
License Management Router - MongoDB Version
Handles license viewing and redemption for the web dashboard
"""

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
from models.license import License
from models.user import User
from .auth_mongo import get_current_user

router = APIRouter(prefix="/api/licenses", tags=["Licenses"])


class LicenseResponse(BaseModel):
    id: str
    user_id: str
    license_key: str
    plan_type: str
    created_at: str
    expires_at: str
    machine_id: Optional[str] = None
    is_active: bool = True


class RedeemLicenseRequest(BaseModel):
    license_key: str


@router.get("/my-licenses")
async def get_my_licenses(current_user = Depends(get_current_user)) -> List[LicenseResponse]:
    """
    Get all licenses purchased or redeemed by the current user
    Returns a list of licenses in the format expected by the frontend
    """
    # Get user from MongoDB
    user = await User.find_one(User.email == current_user["email"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    response_licenses = []
    
    # 1. Get all licenses that have been redeemed/used by this user
    redeemed_licenses = await License.find(
        License.used_by_user_id == str(user.id),
        License.is_used == True
    ).to_list()
    
    for license in redeemed_licenses:
        # Calculate expiry date based on when the license was used
        if license.used_at:
            expires_at = license.used_at + timedelta(days=license.duration_days)
        else:
            expires_at = license.created_at + timedelta(days=license.duration_days)
        
        # Determine if still active
        is_active = expires_at > datetime.utcnow()
        
        response_licenses.append(LicenseResponse(
            id=str(license.id),
            user_id=str(user.id),
            license_key=license.license_key,
            plan_type=license.license_type.upper() if license.license_type else license.license_tier.upper(),
            created_at=license.used_at.isoformat() if license.used_at else license.created_at.isoformat(),
            expires_at=expires_at.isoformat(),
            machine_id=None,  # Not tracked in current system
            is_active=is_active
        ))
    
    # 2. Get all licenses that have been purchased but not yet redeemed
    if user.purchased_licenses:
        # Get license keys from purchased_licenses that aren't already in response_licenses
        redeemed_keys = {lic.license_key for lic in response_licenses}
        
        for purchase in user.purchased_licenses:
            license_key = purchase.get("license_key")
            if license_key and license_key not in redeemed_keys:
                # Fetch the license document to get full details
                license_doc = await License.find_one(License.license_key == license_key)
                if license_doc:
                    # This is a purchased but unredeemed license
                    response_licenses.append(LicenseResponse(
                        id=str(license_doc.id),
                        user_id=str(user.id),
                        license_key=license_key,
                        plan_type=license_doc.license_tier.upper(),
                        created_at=license_doc.created_at.isoformat(),
                        expires_at=None,  # Not redeemed yet, so no expiry
                        machine_id=None,
                        is_active=False  # Not active until redeemed
                    ))
    
    # Sort by created_at (newest first)
    response_licenses.sort(key=lambda x: x.created_at, reverse=True)
    
    return response_licenses


@router.post("/redeem")
async def redeem_license(
    request: RedeemLicenseRequest,
    current_user = Depends(get_current_user)
):
    """
    Redeem a license key and add the duration to the user's license expiry
    If user has time remaining, it adds to the existing time
    """
    # Get user from MongoDB
    user = await User.find_one(User.email == current_user["email"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Find the license
    license = await License.find_one(License.license_key == request.license_key)
    if not license:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="License key not found"
        )
    
    # Check if already used
    if license.is_used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="License key has already been used"
        )
    
    # Calculate new expiry date
    now = datetime.utcnow()
    
    # If user has active license and time remaining, add to existing time
    if user.license_expires_at and user.license_expires_at > now:
        # Add duration to existing expiry
        new_expiry = user.license_expires_at + timedelta(days=license.duration_days)
    else:
        # Start fresh from now
        new_expiry = now + timedelta(days=license.duration_days)
    
    # Update license as used
    license.is_used = True
    license.used_by_user_id = str(user.id)
    license.used_at = now
    await license.save()
    
    # Update user license info
    user.license_active = True
    user.license_expires_at = new_expiry
    user.license_type = license.license_type
    user.license_tier = license.license_tier
    user.updated_at = now
    
    # Mark license as redeemed in purchased_licenses
    if user.purchased_licenses:
        for purchase in user.purchased_licenses:
            if purchase.get("license_key") == request.license_key:
                purchase["redeemed"] = True
                purchase["redeemed_at"] = now
                break
    
    await user.save()
    
    return {
        "message": "License redeemed successfully",
        "license_type": license.license_type,
        "duration_added_days": license.duration_days,
        "new_expiry_date": new_expiry.isoformat(),
        "time_remaining_days": (new_expiry - now).days
    }


@router.get("/stats")
async def get_license_stats(current_user = Depends(get_current_user)):
    """Get license statistics for the current user"""
    # Get user from MongoDB
    user = await User.find_one(User.email == current_user["email"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Get all licenses used by this user
    all_licenses = await License.find(
        License.used_by_user_id == str(user.id),
        License.is_used == True
    ).to_list()
    
    # Count active licenses
    now = datetime.utcnow()
    active_count = 0
    
    for license in all_licenses:
        if license.used_at:
            expires_at = license.used_at + timedelta(days=license.duration_days)
            if expires_at > now:
                active_count += 1
    
    return {
        "total_licenses": len(all_licenses),
        "active_licenses": active_count,
        "current_license_active": user.license_active,
        "current_license_expires_at": user.license_expires_at.isoformat() if user.license_expires_at else None,
        "total_trades": 0,  # TODO: Implement from trading data
        "uptime_days": 0   # TODO: Implement from bot uptime
    }

