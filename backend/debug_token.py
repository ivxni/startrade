"""
Debug script to test if settings endpoint is accessible
This will help us figure out why the MT5 connection test is failing
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from models.user import User
from routers.auth_mongo import get_current_user, create_access_token, SECRET_KEY
from fastapi.security import HTTPAuthorizationCredentials
import jwt

async def main():
    print("=" * 60)
    print("Settings Endpoint Debug Test")
    print("=" * 60)
    
    # Connect to MongoDB
    print("\n[1] Connecting to MongoDB...")
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    await init_beanie(database=client.startrade, document_models=[User])
    print("Connected to MongoDB!")
    
    # Find the test user
    print("\n[2] Finding user...")
    user = await User.find_one(User.email == "angelmvycry@outlook.com")
    if not user:
        print("ERROR: User not found!")
        return
    print(f"Found user: {user.username} ({user.email})")
    
    # Create a token for this user
    print("\n[3] Creating JWT token...")
    token = create_access_token(data={"sub": str(user.id)})
    print(f"Token created: {token[:50]}...")
    print(f"SECRET_KEY: {SECRET_KEY[:20]}...")
    
    # Try to decode the token (without verification)
    print("\n[4] Decoding token WITHOUT verification...")
    unverified = jwt.decode(token, options={"verify_signature": False})
    print(f"Payload: {unverified}")
    
    # Try to decode the token (with verification)
    print("\n[5] Decoding token WITH verification...")
    try:
        verified = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        print(f"Verified Payload: {verified}")
        print("Token verification SUCCESS!")
    except Exception as e:
        print(f"Token verification FAILED: {e}")
        return
    
    # Test the get_current_user function
    print("\n[6] Testing get_current_user dependency...")
    try:
        # Create fake credentials object
        class FakeCredentials:
            def __init__(self, token):
                self.credentials = token
        
        creds = FakeCredentials(token)
        current_user = await get_current_user(creds)
        print(f"get_current_user SUCCESS: {current_user}")
    except Exception as e:
        print(f"get_current_user FAILED: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("Test Complete!")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())

