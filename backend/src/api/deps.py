from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from typing import Dict, Any
from src.auth.jwt_handler import get_current_user_from_token

security = HTTPBearer()

def get_current_user(credentials=Depends(security)) -> Dict[str, Any]:
    """
    Dependency to get the current authenticated user from JWT
    """
    token = credentials.credentials

    user_data = get_current_user_from_token(token)

    if user_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_data