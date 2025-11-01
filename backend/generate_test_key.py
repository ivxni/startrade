"""
Quick script to generate a test license key
"""
import asyncio
import secrets
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from models import License
from config import settings


async def generate_test_key():
    """Generate a test license key directly in database"""
    
    # Connect to MongoDB
    print(f"Connecting to MongoDB...")
    client = AsyncIOMotorClient(settings.mongodb_url)
    
    # Initialize Beanie
    await init_beanie(
        database=client[settings.mongodb_db_name],
        document_models=[License]
    )
    
    print("Connected to MongoDB!")
    
    # Generate a 30-day monthly license key
    key = f"STARTRADE-TEST-{secrets.token_hex(8).upper()}"
    
    license_doc = License(
        license_key=key,
        duration_days=30,
        license_type="monthly",
        price=99.99,
        is_used=False,
        used_by_user_id=None,
        used_at=None,
        created_at=datetime.utcnow()
    )
    
    await license_doc.insert()
    
    print(f"\n============================================")
    print(f"License Key Generated Successfully!")
    print(f"============================================")
    print(f"\nKey: {key}")
    print(f"Duration: 30 days (monthly)")
    print(f"Price: $99.99")
    print(f"\nKey saved to database!")
    print(f"\nCopy this key and paste it in your app to activate!")
    print(f"============================================\n")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(generate_test_key())

