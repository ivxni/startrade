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


def generate_license_key(license_type: str) -> str:
    """Generate a unique license key"""
    # Format: STARTRADE-TYPE-RANDOMCODE
    type_code = license_type.upper()[:4]
    random_code = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(12))
    return f"STARTRADE-{type_code}-{random_code}"


@router.post("/activate")
async def activate_license(
    request: LicenseActivateRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Activate a license key for current user
    """
    # Find license
    license_doc = await License.find_one(
        License.license_key == request.license_key.upper()
    )
    
    if not license_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invalid license key"
        )
    
    if license_doc.is_used:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="License key already used"
        )
    
    # Mark license as used
    license_doc.is_used = True
    license_doc.used_by_user_id = str(current_user.id)  # Convert ObjectId to string
    license_doc.used_at = datetime.utcnow()
    await license_doc.save()
    
    # Update user license
    # If user already has active license, extend it
    if current_user.license_active and current_user.license_expires_at:
        # Extend from current expiry date
        new_expiry = current_user.license_expires_at + timedelta(days=license_doc.duration_days)
    else:
        # Start from now
        new_expiry = datetime.utcnow() + timedelta(days=license_doc.duration_days)
    
    current_user.license_active = True
    current_user.license_expires_at = new_expiry
    current_user.license_type = license_doc.license_type
    await current_user.save()
    
    days_remaining = (new_expiry - datetime.utcnow()).days
    
    return {
        "success": True,
        "message": f"License activated successfully! {license_doc.duration_days} days added.",
        "license_type": license_doc.license_type,
        "expires_at": new_expiry,
        "days_remaining": days_remaining,
    }


@router.get("/status", response_model=LicenseStatusResponse)
async def get_license_status(current_user: User = Depends(get_current_user)):
    """
    Get current user's license status
    """
    days_remaining = None
    
    if current_user.license_expires_at:
        days_remaining = (current_user.license_expires_at - datetime.utcnow()).days
        
        # Update license status if expired
        if days_remaining <= 0:
            current_user.license_active = False
            await current_user.save()
            days_remaining = 0
    
    return LicenseStatusResponse(
        license_active=current_user.license_active,
        license_expires_at=current_user.license_expires_at,
        license_type=current_user.license_type,
        days_remaining=days_remaining,
    )


@router.post("/generate", dependencies=[Depends(get_current_active_admin)])
async def generate_license_keys(request: LicenseCreateRequest):
    """
    ADMIN ONLY: Generate new license keys
    """
    generated_keys = []
    
    for _ in range(request.count):
        key = generate_license_key(request.license_type)
        
        license_doc = License(
            license_key=key,
            duration_days=request.duration_days,
            license_type=request.license_type,
            price=request.price,
        )
        
        await license_doc.insert()
        generated_keys.append(key)
    
    return {
        "success": True,
        "count": len(generated_keys),
        "license_type": request.license_type,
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

