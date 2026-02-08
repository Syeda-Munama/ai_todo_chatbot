from sqlmodel import Session
from contextlib import contextmanager
from fastapi import Depends
from .engine import engine

def get_session():
    """Dependency for database sessions"""
    with Session(engine) as session:
        yield session

# For FastAPI dependency injection
SessionDep = Depends(get_session)