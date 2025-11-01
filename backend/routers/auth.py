"""
Authentication Router
Register, Login, Get Current User
"""

from fastapi import APIRouter, HTTPException, status, Depends
from auth import hash_password, verify_password, create_access_token, get_current_user
from models.user import User
from schemas import UserRegister, UserLogin, Token, UserResponse


router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister):
    """
    Register a new user
    """
    # Check if user already exists
    existing_user = await User.find_one(
        {"$or": [{"email": user_data.email}, {"username": user_data.username}]}
    )
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email or username already exists"
        )
    
    # Create new user
    user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=hash_password(user_data.password),
        full_name=user_data.full_name,
    )
    
    await user.insert()
    
    return UserResponse(
        id=str(user.id),
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        is_active=user.is_active,
        is_admin=user.is_admin,
        created_at=user.created_at,
        license_active=user.license_active,
        license_expires_at=user.license_expires_at,
        license_type=user.license_type,
    )


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin):
    """
    Login and get JWT token
    IMPORTANT: License check is done on frontend after login!
    User can login but gets blocked if license expired.
    """
    from datetime import datetime
    
    # Find user
    user = await User.find_one(User.username == credentials.username)
    
    if not user or not verify_password(credentials.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # Check if license is expired (update status)
    if user.license_expires_at and user.license_expires_at < datetime.utcnow():
        user.license_active = False
        await user.save()
    
    # Create access token (user can login even with expired license)
    # Frontend will check license_active and show activation screen
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Get current authenticated user
    """
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        username=current_user.username,
        full_name=current_user.full_name,
        is_active=current_user.is_active,
        is_admin=current_user.is_admin,
        created_at=current_user.created_at,
        license_active=current_user.license_active,
        license_expires_at=current_user.license_expires_at,
        license_type=current_user.license_type,
    )

