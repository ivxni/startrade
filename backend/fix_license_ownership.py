"""
Fix license ownership - Link all used licenses to the correct user
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from config import settings
from models.user import User
from models.license import License
from beanie import init_beanie


async def fix_licenses():
    """Fix license ownership for user"""
    
    # Connect to MongoDB
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient(settings.mongodb_url)
    
    # Initialize Beanie
    await init_beanie(
        database=client[settings.mongodb_db_name],
        document_models=[User, License]
    )
    
    print("\n=== Fixing License Ownership ===\n")
    
    # Find your user
    user = await User.find_one(User.email == "angelmvycry@outlook.com")
    if not user:
        print("[ERROR] User not found!")
        return
    
    print(f"[OK] User found: {user.full_name}")
    print(f"     User ID (str): {str(user.id)}")
    print(f"     User ID (ObjectId): {user.id}")
    
    # Find all used licenses (both string and ObjectId formats)
    all_licenses = await License.find(License.is_used == True).to_list()
    
    print(f"\n[INFO] Found {len(all_licenses)} used licenses in database")
    
    fixed_count = 0
    for lic in all_licenses:
        print(f"\nChecking license: {lic.license_key}")
        print(f"  used_by_user_id: {lic.used_by_user_id} (type: {type(lic.used_by_user_id).__name__})")
        print(f"  Expected: {str(user.id)} (type: str)")
        
        # Check if this license belongs to the user (handle both ObjectId and string)
        user_id_matches = (
            lic.used_by_user_id == str(user.id) or
            lic.used_by_user_id == user.id or
            str(lic.used_by_user_id) == str(user.id)
        )
        
        if user_id_matches and lic.used_by_user_id != str(user.id):
            print(f"  [FIXING] Converting user_id to string format...")
            lic.used_by_user_id = str(user.id)
            await lic.save()
            fixed_count += 1
            print(f"  [OK] Fixed!")
        elif user_id_matches:
            print(f"  [OK] Already correct format")
        else:
            print(f"  [SKIP] Belongs to different user")
    
    print(f"\n[DONE] Fixed {fixed_count} licenses")
    
    # Verify all licenses now
    user_licenses = await License.find(
        License.used_by_user_id == str(user.id),
        License.is_used == True
    ).to_list()
    
    print(f"\n[VERIFY] User now has {len(user_licenses)} licenses:")
    for lic in user_licenses:
        print(f"  - {lic.license_key} ({lic.license_type}, {lic.duration_days} days)")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(fix_licenses())

