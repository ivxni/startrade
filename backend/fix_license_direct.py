"""
Fix license ownership directly in MongoDB (bypass Beanie validation)
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from config import settings


async def fix_licenses_direct():
    """Fix license ownership directly using pymongo"""
    
    # Connect to MongoDB
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient(settings.mongodb_url)
    db = client[settings.mongodb_db_name]
    
    print("\n=== Fixing License Ownership (Direct MongoDB) ===\n")
    
    # User ID
    user_id = "690552c94bcbeac33b705bc8"
    print(f"Target User ID: {user_id}")
    
    # Find all used licenses
    licenses_collection = db["licenses"]
    all_licenses = await licenses_collection.find({"is_used": True}).to_list(length=100)
    
    print(f"\n[INFO] Found {len(all_licenses)} used licenses")
    
    fixed_count = 0
    for lic in all_licenses:
        print(f"\nLicense: {lic['license_key']}")
        print(f"  Current used_by_user_id: {lic.get('used_by_user_id')} (type: {type(lic.get('used_by_user_id')).__name__})")
        
        # Check if it's an ObjectId that matches our user
        if isinstance(lic.get('used_by_user_id'), ObjectId):
            if str(lic['used_by_user_id']) == user_id:
                print(f"  [FIXING] Converting ObjectId to string...")
                result = await licenses_collection.update_one(
                    {"_id": lic["_id"]},
                    {"$set": {"used_by_user_id": user_id}}
                )
                if result.modified_count > 0:
                    print(f"  [OK] Fixed!")
                    fixed_count += 1
                else:
                    print(f"  [WARNING] Update returned 0 modified")
            else:
                print(f"  [SKIP] Different user: {lic['used_by_user_id']} != {user_id}")
        elif lic.get('used_by_user_id') == user_id:
            print(f"  [OK] Already string format")
        else:
            print(f"  [SKIP] Different user")
    
    print(f"\n[DONE] Fixed {fixed_count} licenses")
    
    # Verify
    user_licenses = await licenses_collection.find({
        "used_by_user_id": user_id,
        "is_used": True
    }).to_list(length=100)
    
    print(f"\n[VERIFY] User now has {len(user_licenses)} licenses:")
    for lic in user_licenses:
        print(f"  - {lic['license_key']} ({lic['license_type']}, {lic['duration_days']} days)")
        print(f"    Used at: {lic.get('used_at')}")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(fix_licenses_direct())

