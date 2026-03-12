"""
Check if license key exists in database
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from models import License
from config import settings


async def check_key():
    """Check if key exists"""
    
    # Connect to MongoDB
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient(settings.mongodb_url)
    
    # Initialize Beanie
    await init_beanie(
        database=client[settings.mongodb_db_name],
        document_models=[License]
    )
    
    print("Connected!\n")
    
    # Check the key
    key_to_check = "STARTRADE-TEST-BF81928CAD84AE14"
    
    license_doc = await License.find_one(License.license_key == key_to_check)
    
    if license_doc:
        print(f"Key found in database!")
        print(f"Key: {license_doc.license_key}")
        print(f"Duration: {license_doc.duration_days} days")
        print(f"Type: {license_doc.license_type}")
        print(f"Is Used: {license_doc.is_used}")
        print(f"Used By: {license_doc.used_by_user_id}")
    else:
        print(f"Key NOT found in database!")
        print(f"\nSearching for all keys...")
        all_licenses = await License.find_all().to_list()
        print(f"Total keys in DB: {len(all_licenses)}")
        for lic in all_licenses:
            print(f"  - {lic.license_key}")
    
    client.close()


if __name__ == "__main__":
    asyncio.run(check_key())

