from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import os
import hashlib
from jose import JWTError, jwt
from sqlmodel import Session, select
from src.database.session import get_session
from src.models.token_blacklist import TokenBlacklist
from src.config.settings import settings

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

def validate_jwt_secret(secret: str) -> str:
    """Validate that the JWT secret is strong enough"""
    if not secret or len(secret) < 32:
        raise ValueError("JWT_SECRET must be at least 32 characters long")
    if secret == "your-super-secret-jwt-key-here-make-it-long-and-random":
        raise ValueError("JWT_SECRET cannot be the default example value")
    return secret

SECRET_KEY = os.getenv("JWT_SECRET")
if not SECRET_KEY:
    raise ValueError("JWT_SECRET environment variable not set")

# Validate the secret
validate_jwt_secret(SECRET_KEY)

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

def add_to_blacklist(token: str, expires_at: datetime):
    """
    Add a token to the blacklist to invalidate it before natural expiration
    """
    token_hash = hashlib.sha256(token.encode()).hexdigest()

    # Use context manager to ensure proper session closing
    for db in get_session():
        blacklist_entry = TokenBlacklist(
            token_hash=token_hash,
            expires_at=expires_at
        )
        db.add(blacklist_entry)
        db.commit()
        break  # We only need the first session from the generator

def is_token_blacklisted(token: str) -> bool:
    """
    Check if a token is in the blacklist
    """
    token_hash = hashlib.sha256(token.encode()).hexdigest()

    # Use context manager to ensure proper session closing
    for db in get_session():
        # Find the token in the blacklist
        stmt = select(TokenBlacklist).where(
            TokenBlacklist.token_hash == token_hash,
            TokenBlacklist.expires_at > datetime.utcnow()
        )
        blacklisted_token = db.exec(stmt).first()

        return blacklisted_token is not None

def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None):
    """
    Create a new access token with the provided data
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire, "iat": datetime.utcnow()})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt

def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Verify the JWT token and return the decoded payload if valid
    Includes check for blacklisted tokens
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        # Check if token is blacklisted
        if is_token_blacklisted(token):
            return None

        return payload
    except JWTError:
        return None

def get_current_user_from_token(token: str) -> Optional[Dict[str, Any]]:
    """
    Extract user information from the token
    """
    payload = verify_token(token)
    if payload is None:
        return None

    # Extract user information from the token
    user_data = {
        "user_id": payload.get("sub"),
        "email": payload.get("email"),
        "name": payload.get("name")
    }

    return user_data