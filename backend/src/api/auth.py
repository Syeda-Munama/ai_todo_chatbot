from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional
from sqlmodel import Session, select
from src.models.user import User, UserCreate, UserRead
from src.auth.jwt_handler import create_access_token
from src.utils.security import verify_password, hash_password
from src.database.session import get_session
from datetime import timedelta, datetime
from pydantic import BaseModel, EmailStr
from slowapi import Limiter
from slowapi.util import get_remote_address
import uuid

# Initialize rate limiter for this router
limiter = Limiter(key_func=get_remote_address)

router = APIRouter(prefix="/auth", tags=["auth"])

# HTTPBearer for token authentication
security = HTTPBearer()

class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/login", response_model=dict)
@limiter.limit("5/minute")  # Limit login attempts to 5 per minute
async def login_user(request: Request, login_request: UserLoginRequest, db: Session = Depends(get_session)):
    """
    Login endpoint that validates user credentials and returns a JWT token
    """
    # Query user by email
    user = db.exec(select(User).where(User.email == login_request.email)).first()

    # Verify user exists and password is correct
    if not user or not verify_password(login_request.password, user.hashed_password):
        # To prevent user enumeration, use generic error message
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Account is deactivated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Prepare user data for JWT
    user_data = {
        "sub": str(user.id),
        "email": user.email,
        "name": f"{user.first_name or ''} {user.last_name or ''}".strip()
    }

    # Create access token
    access_token = create_access_token(
        data=user_data,
        expires_delta=timedelta(minutes=15)  # Shorter expiry for better security
    )

    # Return user data without sensitive information
    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "is_active": user.is_active,
            "email_verified": user.email_verified,
        },
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 900  # 15 minutes in seconds
    }


@router.post("/register", response_model=dict)
@limiter.limit("10/hour")  # Limit registration attempts to 10 per hour
async def register_user(request: Request, user_create: UserCreate, db: Session = Depends(get_session)):
    """
    Register a new user and return JWT token
    """
    # Check if user already exists
    existing_user = db.exec(select(User).where(User.email == user_create.email)).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )

    # Hash the password
    hashed_password = hash_password(user_create.password)

    # Create user using direct SQL insert to bypass SQLModel initialization issues
    user_id = uuid.uuid4()
    current_time = datetime.utcnow()

    # Use raw SQL to insert without SQLModel initialization
    from sqlalchemy import text
    db.execute(
        text("""INSERT INTO "user" (id, email, first_name, last_name, is_active, email_verified, hashed_password, created_at, updated_at)
           VALUES (:id, :email, :first_name, :last_name, :is_active, :email_verified, :hashed_password, :created_at, :updated_at)"""),
        {
            "id": user_id,
            "email": user_create.email,
            "first_name": user_create.first_name,
            "last_name": user_create.last_name,
            "is_active": True,
            "email_verified": False,
            "hashed_password": hashed_password,
            "created_at": current_time,
            "updated_at": current_time
        }
    )
    db.commit()

    # Create a simple dict for the user without instantiating the User model
    user = {
        "id": user_id,
        "email": user_create.email,
        "first_name": user_create.first_name,
        "last_name": user_create.last_name,
        "is_active": True,
        "email_verified": False,
        "created_at": current_time,
        "updated_at": current_time
    }

    # Prepare user data for JWT
    user_data = {
        "sub": str(user["id"]),
        "email": user["email"],
        "name": f"{user.get('first_name', '') or ''} {user.get('last_name', '') or ''}".strip()
    }

    # Create access token
    access_token = create_access_token(
        data=user_data,
        expires_delta=timedelta(minutes=15)  # Shorter expiry for better security
    )

    # Return user data without sensitive information
    return {
        "user": {
            "id": user["id"],
            "email": user["email"],
            "first_name": user.get("first_name"),
            "last_name": user.get("last_name"),
            "is_active": user["is_active"],
            "email_verified": user["email_verified"],
        },
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 900  # 15 minutes in seconds
    }


@router.post("/refresh")
@limiter.limit("30/minute")  # Limit refresh attempts
async def refresh_token(request: Request):
    """
    Refresh an expired access token
    """
    raise HTTPException(status_code=501, detail="Refresh token functionality not implemented yet")


@router.post("/logout")
@limiter.limit("60/minute")  # Limit logout attempts
async def logout_user(request: Request, token: HTTPAuthorizationCredentials = Depends(security)):
    """
    Logout user (invalidate token by adding to blacklist)
    """
    from src.auth.jwt_handler import add_to_blacklist
    from datetime import datetime, timedelta
    from jose import jwt

    # Get the actual token string from credentials
    token_str = token.credentials

    # Add the token to the blacklist until it naturally expires
    # This will make it invalid for future requests
    payload = None
    try:
        from src.config.settings import settings
        decoded_payload = jwt.decode(token_str, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        exp_time = datetime.utcfromtimestamp(decoded_payload['exp'])
    except:
        # If we can't decode the token, use a default expiration of 15 minutes
        exp_time = datetime.utcnow() + timedelta(minutes=15)

    add_to_blacklist(token_str, exp_time)

    return {"message": "Successfully logged out and token invalidated"}


@router.get("/me", response_model=dict)
async def get_current_user(
    token: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_session)
):
    """
    Get the currently authenticated user's information
    """
    from src.auth.jwt_handler import verify_token
    import uuid

    # Get the actual token string from credentials
    token_str = token.credentials

    # Verify the token and extract payload
    payload = verify_token(token_str)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract user_id from token
    user_id_str = payload.get("sub")
    if not user_id_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload",
        )

    # Convert string UUID to UUID object
    try:
        user_id = uuid.UUID(user_id_str)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID in token",
        )

    # Fetch user from database
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Return user data without sensitive information
    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "is_active": user.is_active,
            "email_verified": user.email_verified,
        }
    }