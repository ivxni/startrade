"""
License Management Router - License CRUD and validation
"""

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, timedelta
import json
import secrets
from pathlib import Path
from .auth_mongo import get_current_user

router = APIRouter(prefix="/api/licenses", tags=["Licenses"])

# License database file
LICENSES_FILE = Path(__file__).parent.parent / "data" / "licenses.json"
LICENSES_FILE.parent.mkdir(exist_ok=True)

# Initialize licenses file
if not LICENSES_FILE.exists():
    with open(LICENSES_FILE, 'w') as f:
        json.dump([], f)


class LicenseCreate(BaseModel):
    plan_type: str  # "WEEK", "MONTH", "YEAR"
    payment_method: Optional[str] = "stripe"


class License(BaseModel):
    id: str
    user_id: str
    license_key: str
    plan_type: str
    created_at: str
    expires_at: str
    machine_id: Optional[str] = None
    is_active: bool = True


def load_licenses():
    """Load licenses from JSON file"""
    try:
        with open(LICENSES_FILE, 'r') as f:
            return json.load(f)
    except:
        return []


def save_licenses(licenses):
    """Save licenses to JSON file"""
    with open(LICENSES_FILE, 'w') as f:
        json.dump(licenses, f, indent=2)


def generate_license_key() -> str:
    """Generate a unique license key"""
    prefix = "AITRADE"
    segments = [
        secrets.token_hex(4).upper(),
        secrets.token_hex(4).upper(),
        secrets.token_hex(4).upper(),
        secrets.token_hex(4).upper()
    ]
    return f"{prefix}-{'-'.join(segments)}"


def get_expiry_date(plan_type: str) -> datetime:
    """Calculate expiry date based on plan type"""
    now = datetime.utcnow()
    
    if plan_type == "WEEK":
        return now + timedelta(days=7)
    elif plan_type == "MONTH":
        return now + timedelta(days=30)
    elif plan_type == "YEAR":
        return now + timedelta(days=365)
    else:
        return now + timedelta(days=30)  # Default to month


@router.get("/my-licenses")
async def get_my_licenses(current_user = Depends(get_current_user)) -> List[License]:
    """Get all licenses for the current user"""
    licenses = load_licenses()
    user_licenses = [l for l in licenses if l["user_id"] == current_user["id"]]
    return user_licenses


@router.post("/create")
async def create_license(
    license_data: LicenseCreate,
    current_user = Depends(get_current_user)
) -> License:
    """Create a new license for the current user"""
    licenses = load_licenses()
    
    # Generate license
    license_id = f"lic_{len(licenses) + 1}_{int(datetime.utcnow().timestamp())}"
    license_key = generate_license_key()
    created_at = datetime.utcnow()
    expires_at = get_expiry_date(license_data.plan_type)
    
    new_license = {
        "id": license_id,
        "user_id": current_user["id"],
        "license_key": license_key,
        "plan_type": license_data.plan_type,
        "created_at": created_at.isoformat(),
        "expires_at": expires_at.isoformat(),
        "machine_id": None,
        "is_active": True,
        "payment_method": license_data.payment_method,
        "payment_status": "completed"
    }
    
    licenses.append(new_license)
    save_licenses(licenses)
    
    return new_license


@router.get("/validate/{license_key}")
async def validate_license(license_key: str, machine_id: Optional[str] = None):
    """Validate a license key"""
    licenses = load_licenses()
    
    # Find license
    license = next((l for l in licenses if l["license_key"] == license_key), None)
    if not license:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="License key not found"
        )
    
    # Check if expired
    expires_at = datetime.fromisoformat(license["expires_at"])
    if datetime.utcnow() > expires_at:
        return {
            "valid": False,
            "reason": "expired",
            "expires_at": license["expires_at"]
        }
    
    # Check if active
    if not license.get("is_active", True):
        return {
            "valid": False,
            "reason": "deactivated"
        }
    
    # Check machine binding
    if license.get("machine_id") and machine_id:
        if license["machine_id"] != machine_id:
            return {
                "valid": False,
                "reason": "machine_mismatch",
                "registered_machine": license["machine_id"]
            }
    elif machine_id and not license.get("machine_id"):
        # Bind to this machine
        for l in licenses:
            if l["license_key"] == license_key:
                l["machine_id"] = machine_id
                break
        save_licenses(licenses)
    
    return {
        "valid": True,
        "license": license,
        "expires_at": license["expires_at"],
        "plan_type": license["plan_type"]
    }


@router.get("/stats")
async def get_license_stats(current_user = Depends(get_current_user)):
    """Get license statistics for the current user"""
    licenses = load_licenses()
    user_licenses = [l for l in licenses if l["user_id"] == current_user["id"]]
    
    now = datetime.utcnow()
    active_licenses = [
        l for l in user_licenses 
        if datetime.fromisoformat(l["expires_at"]) > now and l.get("is_active", True)
    ]
    
    return {
        "total_licenses": len(user_licenses),
        "active_licenses": len(active_licenses),
        "total_trades": 0,  # TODO: Implement from trading data
        "uptime_days": 0   # TODO: Implement from bot uptime
    }


@router.delete("/{license_id}")
async def delete_license(
    license_id: str,
    current_user = Depends(get_current_user)
):
    """Delete (deactivate) a license"""
    licenses = load_licenses()
    
    # Find license and verify ownership
    license = next((l for l in licenses if l["id"] == license_id), None)
    if not license:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="License not found"
        )
    
    if license["user_id"] != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this license"
        )
    
    # Deactivate instead of delete
    for l in licenses:
        if l["id"] == license_id:
            l["is_active"] = False
            break
    
    save_licenses(licenses)
    
    return {"message": "License deactivated successfully"}

