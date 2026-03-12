"""
Database Connection & Initialization
"""

from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from config import settings
from models import User, Trade, License


# MongoDB client (will be initialized in lifespan)
mongodb_client: AsyncIOMotorClient = None


async def connect_to_mongo():
    """Connect to MongoDB and initialize Beanie"""
    global mongodb_client
    
    print(f"🔌 Connecting to MongoDB at {settings.mongodb_url}")
    
    mongodb_client = AsyncIOMotorClient(settings.mongodb_url)
    
    # Initialize Beanie with all models
    await init_beanie(
        database=mongodb_client[settings.mongodb_db_name],
        document_models=[User, Trade, License]
    )
    
    print("✅ Connected to MongoDB!")


async def close_mongo_connection():
    """Close MongoDB connection"""
    global mongodb_client
    
    if mongodb_client:
        mongodb_client.close()
        print("🔌 Closed MongoDB connection")

