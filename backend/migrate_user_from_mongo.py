"""
Migrate user from MongoDB to JSON file for website auth
"""
import json
from pathlib import Path
from datetime import datetime

USERS_FILE = Path(__file__).parent / "data" / "users.json"
USERS_FILE.parent.mkdir(exist_ok=True)

def migrate_user():
    """Migrate your MongoDB user to JSON file"""
    
    # Your MongoDB user data
    mongo_user = {
        "_id": "690552c94bcbeac33b705bc8",
        "email": "angelmvycry@outlook.com",
        "username": "angel",
        "hashed_password": "$2b$12$ckec17itNVXix9QEYBmtUeL2Z/4WvigdCRi9SrWWtdfImsx2pA496",
        "full_name": "Can",
        "is_active": True,
        "is_admin": False,
        "created_at": "2025-11-01T00:22:33.525+00:00"
    }
    
    # Load existing users from JSON
    try:
        with open(USERS_FILE, 'r') as f:
            users = json.load(f)
    except:
        users = []
    
    # Check if user already exists
    existing_user = next((u for u in users if u["email"] == mongo_user["email"]), None)
    if existing_user:
        print(f"[INFO] User {mongo_user['email']} already exists in JSON database")
        print("Current user data:")
        print(f"  ID: {existing_user['id']}")
        print(f"  Name: {existing_user['name']}")
        print(f"  Email: {existing_user['email']}")
        return
    
    # Create new user in JSON format
    new_user = {
        "id": f"user_mongo_{mongo_user['_id']}",
        "name": mongo_user["full_name"],
        "email": mongo_user["email"],
        "password": mongo_user["hashed_password"],  # Keep the existing hash!
        "created_at": mongo_user["created_at"],
        "licenses": []
    }
    
    users.append(new_user)
    
    # Save to JSON
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)
    
    print("[SUCCESS] User migrated from MongoDB to JSON!")
    print(f"\n  Name: {new_user['name']}")
    print(f"  Email: {new_user['email']}")
    print(f"  Password Hash: {new_user['password'][:50]}...")
    print(f"\n[IMPORTANT] Your existing password from the Electron app will work!")
    print(f"Total users in JSON database: {len(users)}")

if __name__ == "__main__":
    migrate_user()

