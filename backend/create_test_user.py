"""
Create a test user for login testing
"""
import json
import bcrypt
from datetime import datetime
from pathlib import Path

USERS_FILE = Path(__file__).parent / "data" / "users.json"
USERS_FILE.parent.mkdir(exist_ok=True)

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def create_test_user():
    """Create a test user"""
    # Load existing users
    try:
        with open(USERS_FILE, 'r') as f:
            users = json.load(f)
    except:
        users = []
    
    # Check if test user already exists
    test_email = "test@test.com"
    if any(u["email"] == test_email for u in users):
        print(f"[ERROR] User {test_email} already exists!")
        print("Delete backend/data/users.json or use a different email")
        return
    
    # Create test user
    test_user = {
        "id": f"user_test_{int(datetime.now().timestamp())}",
        "name": "Test User",
        "email": test_email,
        "password": hash_password("Test123456"),  # Password: Test123456
        "created_at": datetime.now().isoformat(),
        "licenses": []
    }
    
    users.append(test_user)
    
    # Save users
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)
    
    print("[SUCCESS] Test user created successfully!")
    print(f"   Email: {test_email}")
    print(f"   Password: Test123456")
    print(f"   Total users: {len(users)}")

if __name__ == "__main__":
    create_test_user()

