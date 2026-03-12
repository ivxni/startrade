"""
Test script to verify license system is working correctly
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from datetime import datetime, timedelta
from config import settings
from models.user import User
from models.license import License
from beanie import init_beanie


async def test_license_system():
    """Test the license system with your data"""
    
    # Connect to MongoDB
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient(settings.mongodb_url)
    
    # Initialize Beanie
    await init_beanie(
        database=client[settings.mongodb_db_name],
        document_models=[User, License]
    )
    
    print("\n=== Testing License System ===\n")
    
    # 1. Find your user
    user = await User.find_one(User.email == "angelmvycry@outlook.com")
    if not user:
        print("[ERROR] User not found!")
        return
    
    print(f"[OK] User found: {user.full_name} ({user.email})")
    print(f"     User ID: {user.id}")
    print(f"     Current License: {user.license_type}")
    print(f"     License Active: {user.license_active}")
    print(f"     Expires At: {user.license_expires_at}")
    
    # 2. Find all licenses used by this user
    licenses = await License.find(
        License.used_by_user_id == str(user.id),
        License.is_used == True
    ).to_list()
    
    print(f"\n[OK] Found {len(licenses)} redeemed licenses:")
    for i, lic in enumerate(licenses, 1):
        expires_at = lic.used_at + timedelta(days=lic.duration_days) if lic.used_at else None
        status = "Active" if expires_at and expires_at > datetime.utcnow() else "Expired"
        
        print(f"\n  License {i}:")
        print(f"    Key: {lic.license_key}")
        print(f"    Type: {lic.license_type}")
        print(f"    Duration: {lic.duration_days} days")
        print(f"    Used At: {lic.used_at}")
        print(f"    Expires: {expires_at}")
        print(f"    Status: {status}")
    
    # 3. Check for unused licenses (if any)
    unused = await License.find(License.is_used == False).to_list()
    if unused:
        print(f"\n[INFO] Found {len(unused)} unused licenses in database:")
        for lic in unused[:5]:  # Show first 5
            print(f"  - {lic.license_key} ({lic.license_type}, {lic.duration_days} days)")
    
    # 4. Calculate total time from all licenses
    total_days = sum(lic.duration_days for lic in licenses)
    print(f"\n[SUMMARY]")
    print(f"  Total licenses redeemed: {len(licenses)}")
    print(f"  Total days purchased: {total_days} days")
    print(f"  Current expiry: {user.license_expires_at}")
    
    if user.license_expires_at:
        days_left = (user.license_expires_at - datetime.utcnow()).days
        print(f"  Days remaining: {days_left} days")
    
    client.close()
    print("\n[DONE] License system test completed!")


if __name__ == "__main__":
    asyncio.run(test_license_system())

