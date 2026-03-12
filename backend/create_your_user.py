"""
Create your personal user account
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

def create_user(name: str, email: str, password: str):
    """Create a new user"""
    # Load existing users
    try:
        with open(USERS_FILE, 'r') as f:
            users = json.load(f)
    except:
        users = []
    
    # Check if user already exists
    if any(u["email"] == email for u in users):
        print(f"[INFO] User {email} already exists!")
        print("If you want to reset the password, delete backend/data/users.json and run again")
        return
    
    # Create user
    new_user = {
        "id": f"user_{len(users) + 1}_{int(datetime.now().timestamp())}",
        "name": name,
        "email": email,
        "password": hash_password(password),
        "created_at": datetime.now().isoformat(),
        "licenses": []
    }
    
    users.append(new_user)
    
    # Save users
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)
    
    print("[SUCCESS] User created successfully!")
    print(f"   Name: {name}")
    print(f"   Email: {email}")
    print(f"   Password: {password}")
    print(f"\nYou can now login on the website with these credentials!")

if __name__ == "__main__":
    # CREATE YOUR USER HERE
    create_user(
        name="Angel",
        email="angelmvycry@outlook.com",
        password="YourPassword123"  # CHANGE THIS TO YOUR DESIRED PASSWORD
    )

