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
    duration_days: int  # 7, 30, 90, 365 days
    is_used: bool = False
    used_by_user_id: Optional[str] = None  # Store as string (user ID)
    used_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    # License info
    license_type: str  # "trial", "weekly", "monthly", "quarterly", "yearly"
    price: float = 0.0
    
    class Settings:
        name = "licenses"
        indexes = [
            "license_key",
            "is_used",
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "license_key": "STARTRADE-WEEK-ABC123XYZ",
                "duration_days": 7,
                "license_type": "weekly",
                "price": 29.99,
            }
        }

