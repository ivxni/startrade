"""
License Model for MongoDB
"""

from beanie import Document
from pydantic import Field
from typing import Optional
from datetime import datetime


class License(Document):
    """License document for MongoDB"""
    
    license_key: str = Field(..., unique=True, index=True)
    duration_days: int  # 7, 30, 365 days
    is_used: bool = False
    used_by_user_id: Optional[str] = None  # Store as string (user ID)
    used_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # License info
    license_tier: str  # "starter", "monthly", "yearly"
    price: float = 0.0
    
    # Legacy field for compatibility
    license_type: Optional[str] = None
    
    class Settings:
        name = "licenses"
        indexes = [
            "license_key",
            "is_used",
            "license_tier",
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "license_key": "STARTRADE-STAR-ABC123XYZ",
                "duration_days": 7,
                "license_tier": "starter",
                "price": 45.00,
            }
        }

