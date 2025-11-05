"""
Test login functionality directly
"""
import json
import bcrypt
from pathlib import Path

USERS_FILE = Path(__file__).parent / "data" / "users.json"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception as e:
        print(f"[ERROR] Error verifying password: {e}")
        return False

def test_login(email: str, password: str):
    """Test login with given credentials"""
    print(f"\n[TEST] Testing login for: {email}")
    print(f"   Password: {password}")
    
    # Load users
    try:
        with open(USERS_FILE, 'r') as f:
            users = json.load(f)
        print(f"[OK] Loaded {len(users)} users from database")
    except FileNotFoundError:
        print("[ERROR] Users file not found! Run create_test_user.py first")
        return
    except Exception as e:
        print(f"[ERROR] Error loading users: {e}")
        return
    
    # Find user
    user = next((u for u in users if u["email"] == email), None)
    if not user:
        print(f"[ERROR] User with email {email} not found!")
        print(f"   Available emails: {[u['email'] for u in users]}")
        return
    
    print(f"[OK] User found: {user['name']}")
    print(f"   Created: {user['created_at']}")
    
    # Verify password
    stored_hash = user["password"]
    print(f"   Stored hash: {stored_hash[:50]}...")
    
    is_valid = verify_password(password, stored_hash)
    
    if is_valid:
        print("[SUCCESS] Password is correct!")
        print("   Login should work")
    else:
        print("[ERROR] Password is incorrect!")
        print("   This is why you get 401 Unauthorized")

if __name__ == "__main__":
    # Test with default test user
    test_login("test@test.com", "Test123456")
    
    # You can also test with your own credentials
    # test_login("your@email.com", "YourPassword")

