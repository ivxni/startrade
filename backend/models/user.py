"""
User Model for MongoDB
"""

from beanie import Document
from pydantic import EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class User(Document):
    """User document for MongoDB"""
    
    email: EmailStr = Field(..., unique=True, index=True)
    username: str = Field(..., unique=True, index=True)
    hashed_password: str
    full_name: Optional[str] = None
    is_active: bool = True
    is_admin: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Email Verification
    email_verified: bool = False
    verification_code: Optional[str] = None
    verification_code_expires: Optional[datetime] = None
    
    # MT5 Credentials are NEVER stored in database!
    # They are stored encrypted in client's localStorage only.
    
    # Trading Settings (stored in DB for statistics)
    max_risk_per_trade: float = 0.75  # % (will be adapted for small accounts)
    max_daily_loss: float = 8.0  # %
    max_positions: int = 5
    min_confidence: float = 55.0  # % (Higher threshold = better quality trades)
    
    # License System
    license_active: bool = False
    license_expires_at: Optional[datetime] = None
    license_tier: str = "none"  # "none", "starter", "monthly", "yearly"
    has_purchased_starter: bool = False  # Track if user ever bought starter (can only buy once)
    
    # Pending Tier Change (for downgrades)
    pending_tier_change: Optional[Dict[str, Any]] = None  # {"new_tier": "monthly", "effective_date": datetime, "purchased_at": datetime}
    
    # Purchase History
    purchased_licenses: Optional[List[Dict[str, Any]]] = []  # List of purchased license keys
    
    # Legacy field for compatibility
    license_type: Optional[str] = None
    
    class Settings:
        name = "users"
        indexes = [
            "email",
            "username",
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@weblabs.com",
                "username": "trader123",
                "full_name": "John Doe",
                "max_risk_per_trade": 0.75,
                "max_daily_loss": 8.0,
                "max_positions": 5,
            }
        }

