"""
Authentication Router - MongoDB Version
User registration, login, and management using MongoDB
WITH EMAIL VERIFICATION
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
import secrets
import string
from pathlib import Path

from models.user import User
from services.email_service import email_service

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
security = HTTPBearer()

# Secret key for JWT (in production, use environment variable)
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_DAYS = 30

# Verification codes file
VERIFICATION_CODES_FILE = Path(__file__).parent.parent / "data" / "verification_codes.json"
VERIFICATION_CODES_FILE.parent.mkdir(exist_ok=True)

# Initialize verification codes file
if not VERIFICATION_CODES_FILE.exists():
    with open(VERIFICATION_CODES_FILE, 'w') as f:
        json.dump({}, f)


class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str


class EmailVerificationRequest(BaseModel):
    email: EmailStr


class VerifyCodeRequest(BaseModel):
    email: EmailStr
    code: str


class UserLogin(BaseModel):
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    password: str


class UserResponse(BaseModel):
    id: str
    name: str
    email: str
    created_at: str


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
        expire = datetime.now() + expires_delta
    else:
        expire = datetime.now() + timedelta(days=ACCESS_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def load_verification_codes():
    """Load verification codes from JSON file"""
    try:
        with open(VERIFICATION_CODES_FILE, 'r') as f:
            return json.load(f)
    except:
        return {}


def save_verification_codes(codes):
    """Save verification codes to JSON file"""
    with open(VERIFICATION_CODES_FILE, 'w') as f:
        json.dump(codes, f, indent=2)


def generate_verification_code():
    """Generate a 6-digit verification code"""
    return ''.join(secrets.choice(string.digits) for _ in range(6))


async def send_verification_email(email: str, code: str, username: str = "User"):
    """
    Send verification code via email using SMTP
    """
    # Print to console for debugging
    print(f"""
    =====================================
    EMAIL VERIFICATION CODE
    =====================================
    To: {email}
    Code: {code}
    
    This code expires in 10 minutes.
    =====================================
    """)
    
    # Send actual email via SMTP
    try:
        success = await email_service.send_verification_email(email, username, code)
        if success:
            print(f"✅ Email sent successfully to {email}")
        else:
            print(f"❌ Failed to send email to {email}")
        return success
    except Exception as e:
        print(f"❌ Email service error: {e}")
        return False


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user from JWT token"""
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        
        if user_id is None:
            print("[AUTH] ERROR: No user_id in token payload")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        # Load user from MongoDB
        user = await User.get(user_id)
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        return {
            "id": str(user.id),
            "email": user.email,
            "name": user.full_name or user.username,
            "username": user.username
        }
        
    except jwt.ExpiredSignatureError:
        print("[AUTH] ERROR: Token expired")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError as e:
        print(f"[AUTH] ERROR: JWT validation failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )
    except Exception as e:
        print(f"[AUTH] ERROR: Unexpected error: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials"
        )


async def get_current_active_admin(current_user = Depends(get_current_user)):
    """Get current user and verify they are an admin"""
    # Get full user from MongoDB
    user = await User.get(current_user["id"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Check if user is admin (you can add an is_admin field to User model)
    # For now, we'll just check if email matches a specific admin email
    ADMIN_EMAILS = ["admin@startrade.com", "angelmvycry@outlook.com"]
    if user.email not in ADMIN_EMAILS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return current_user


@router.post("/send-verification-code")
async def send_verification_code(request: EmailVerificationRequest):
    """
    Send verification code to email
    Step 1 of registration process
    """
    # Check if email already exists in MongoDB
    existing_user = await User.find_one(User.email == request.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Generate verification code
    code = generate_verification_code()
    
    # Store code with expiration (10 minutes)
    codes = load_verification_codes()
    codes[request.email] = {
        "code": code,
        "expires_at": (datetime.utcnow() + timedelta(minutes=10)).isoformat(),
        "attempts": 0,
        "verified": False
    }
    save_verification_codes(codes)
    
    # Send email
    await send_verification_email(request.email, code, request.email.split('@')[0])
    
    return {
        "success": True,
        "message": "Verification code sent to email",
        "email": request.email
    }


@router.post("/verify-code")
async def verify_code(request: VerifyCodeRequest):
    """
    Verify the code sent to email
    Step 2 of registration process
    """
    codes = load_verification_codes()
    
    if request.email not in codes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No verification code found. Please request a new code."
        )
    
    stored_data = codes[request.email]
    
    # Check expiration
    if datetime.fromisoformat(stored_data["expires_at"]) < datetime.utcnow():
        del codes[request.email]
        save_verification_codes(codes)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Verification code expired. Please request a new code."
        )
    
    # Check attempts (max 5)
    if stored_data["attempts"] >= 5:
        del codes[request.email]
        save_verification_codes(codes)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed attempts. Please request a new code."
        )
    
    # Verify code
    if stored_data["code"] != request.code:
        stored_data["attempts"] += 1
        codes[request.email] = stored_data
        save_verification_codes(codes)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid verification code"
        )
    
    # Mark as verified
    stored_data["verified"] = True
    codes[request.email] = stored_data
    save_verification_codes(codes)
    
    return {
        "success": True,
        "message": "Email verified successfully",
        "email": request.email
    }


@router.post("/register")
async def register(user_data: UserRegister):
    """Register a new user (Step 3 - requires email verification)"""
    # Check if email was verified
    codes = load_verification_codes()
    if user_data.email not in codes or not codes[user_data.email].get("verified"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email not verified. Please verify your email first."
        )
    
    # Check if user already exists
    existing_user = await User.find_one(User.email == user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create username from email (before @)
    username = user_data.email.split('@')[0]
    
    # Check if username exists, if so, add number
    existing_username = await User.find_one(User.username == username)
    if existing_username:
        # Add random number
        import random
        username = f"{username}{random.randint(100, 999)}"
    
    # Hash password
    hashed_password = hash_password(user_data.password)
    
    # Create user
    new_user = User(
        email=user_data.email,
        username=username,
        hashed_password=hashed_password,
        full_name=user_data.name,
        is_active=True,
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    
    await new_user.save()
    
    # Clean up verification code
    codes = load_verification_codes()
    if user_data.email in codes:
        del codes[user_data.email]
        save_verification_codes(codes)
    
    # Create access token
    access_token = create_access_token(data={"sub": str(new_user.id)})
    
    return {
        "token": access_token,
        "access_token": access_token,
        "user": {
            "id": str(new_user.id),
            "name": new_user.full_name,
            "email": new_user.email
        }
    }


@router.post("/login")
async def login(credentials: UserLogin):
    """Login user (accepts email or username)"""
    # Validate that either email or username is provided
    if not credentials.email and not credentials.username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either email or username is required"
        )
    
    # Find user by email or username
    user = None
    if credentials.email:
        user = await User.find_one(User.email == credentials.email)
    elif credentials.username:
        # Try to find by username, or by email (in case user enters email as username)
        user = await User.find_one(User.username == credentials.username)
        if not user:
            user = await User.find_one(User.email == credentials.username)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return {
        "token": access_token,
        "access_token": access_token,
        "user": {
            "id": str(user.id),
            "name": user.full_name or user.username,
            "email": user.email
        }
    }


@router.get("/me")
async def get_me(current_user = Depends(get_current_user)):
    """Get current user info"""
    # Get full user data from MongoDB
    user = await User.get(current_user["id"])
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Format purchased_licenses with proper date serialization
    purchased_licenses = []
    for license in getattr(user, 'purchased_licenses', []):
        formatted_license = dict(license)
        # Convert datetime objects to ISO strings
        if 'purchased_at' in formatted_license and hasattr(formatted_license['purchased_at'], 'isoformat'):
            formatted_license['purchased_at'] = formatted_license['purchased_at'].isoformat()
        if 'expires_at' in formatted_license and hasattr(formatted_license['expires_at'], 'isoformat'):
            formatted_license['expires_at'] = formatted_license['expires_at'].isoformat()
        purchased_licenses.append(formatted_license)
    
    return {
        "id": str(user.id),
        "name": user.full_name or user.username,
        "email": user.email,
        "username": user.username,
        "license_active": user.license_active,
        "license_expires_at": user.license_expires_at.isoformat() if user.license_expires_at else None,
        "license_type": user.license_type,
        "license_tier": getattr(user, 'license_tier', 'none'),
        "has_purchased_starter": getattr(user, 'has_purchased_starter', False),
        "purchased_licenses": purchased_licenses,
        "pending_tier_change": getattr(user, 'pending_tier_change', None),
        "created_at": user.created_at.isoformat()
    }

