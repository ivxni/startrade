"""
Backend Configuration
Load settings from environment variables
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""
    
    # MongoDB
    mongodb_url: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "startrade"
    
    # JWT
    jwt_secret_key: str = "your-super-secret-jwt-key-change-this-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 43200  # 30 days
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: str = "http://localhost:3000,http://localhost:3001,http://localhost:8000"  # Comma-separated string
    
    # Stripe
    stripe_secret_key: str = ""  # Set in .env
    stripe_publishable_key: str = ""  # Set in .env
    stripe_webhook_secret: str = ""  # Set in .env
    frontend_url: str = "http://localhost:3001"
    
    # Email (SMTP)
    smtp_host: str = "smtp.ionos.de"
    smtp_port: int = 587
    smtp_user: str = ""  # Set in .env
    smtp_password: str = ""  # Set in .env
    smtp_from_email: str = "noreply@startrade.app"
    smtp_from_name: str = "StarTrade AI"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from .env
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Convert comma-separated CORS origins to list"""
        return [origin.strip() for origin in self.cors_origins.split(",")]


settings = Settings()

