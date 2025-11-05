"""
Authentication Router - User registration, login, and management
"""

from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, EmailStr
from typing import Optional
import jwt
import bcrypt
from datetime import datetime, timedelta
import os
import json
from pathlib import Path

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
security = HTTPBearer()

# Secret key for JWT (in production, use environment variable)
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 30

# User database file (simple JSON file for now)
USERS_FILE = Path(__file__).parent.parent / "data" / "users.json"
USERS_FILE.parent.mkdir(exist_ok=True)

# Initialize users file if it doesn't exist
if not USERS_FILE.exists():
    with open(USERS_FILE, 'w') as f:
        json.dump([], f)


class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    password: str


class User(BaseModel):
    id: str
    name: str
    email: str
    created_at: str


def load_users():
    """Load users from JSON file"""
    try:
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    except:
        return []


def save_users(users):
    """Save users to JSON file"""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)


def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user from JWT token"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        # Load user from database
        users = load_users()
        user = next((u for u in users if u["id"] == user_id), None)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        return user
        
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )


@router.post("/register")
async def register(user_data: UserRegister):
    """Register a new user"""
    users = load_users()
    
    # Check if email already exists
    if any(u["email"] == user_data.email for u in users):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    user_id = f"user_{len(users) + 1}_{int(datetime.utcnow().timestamp())}"
    hashed_pwd = hash_password(user_data.password)
    
    new_user = {
        "id": user_id,
        "name": user_data.name,
        "email": user_data.email,
        "password": hashed_pwd,
        "created_at": datetime.utcnow().isoformat(),
        "licenses": []
    }
    
    users.append(new_user)
    save_users(users)
    
    # Create access token
    access_token = create_access_token(data={"sub": user_id})
    
    return {
        "token": access_token,
        "user": {
            "id": user_id,
            "name": user_data.name,
            "email": user_data.email
        }
    }


@router.post("/login")
async def login(credentials: UserLogin):
    """Login user (accepts email or username)"""
    users = load_users()
    
    # Validate that either email or username is provided
    if not credentials.email and not credentials.username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either email or username is required"
        )
    
    # Find user by email or username
    user = None
    if credentials.email:
        user = next((u for u in users if u.get("email") == credentials.email), None)
    elif credentials.username:
        # Try to find by username field, or if email matches username
        user = next((u for u in users if u.get("username") == credentials.username or u.get("email") == credentials.username), None)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user["password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": user["id"]})
    
    return {
        "token": access_token,
        "access_token": access_token,  # Add this for compatibility
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user.get("email", "")
        }
    }


@router.get("/me")
async def get_me(current_user = Depends(get_current_user)):
    """Get current user info"""
    return {
        "id": current_user["id"],
        "name": current_user["name"],
        "email": current_user["email"],
        "created_at": current_user["created_at"]
    }


@router.put("/me")
async def update_me(
    name: Optional[str] = None,
    current_user = Depends(get_current_user)
):
    """Update current user info"""
    users = load_users()
    
    # Find and update user
    for user in users:
        if user["id"] == current_user["id"]:
            if name:
                user["name"] = name
            break
    
    save_users(users)
    
    return {
        "id": current_user["id"],
        "name": name or current_user["name"],
        "email": current_user["email"]
    }
