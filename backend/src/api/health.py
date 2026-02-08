"""
Health Check API

Endpoint for checking system health and connectivity.
"""

from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select
from src.database.session import get_session
from src.models.user import User


router = APIRouter()


@router.get("/api/health")
async def health_check():
    """
    Health check endpoint (T064).

    Verifies:
    - Database connectivity
    - OpenAI API connectivity

    Returns:
        dict: Health status with component status

    Example:
        >>> response = health_check()
        >>> response["status"]
        "healthy"
    """
    health_status = {
        "status": "healthy",
        "components": {}
    }

    # Check database connectivity
    try:
        for session in get_session():
            # Try to execute a simple query
            session.exec(select(User).limit(1)).first()
            health_status["components"]["database"] = {
                "status": "healthy",
                "message": "Database connection successful"
            }
            break
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["components"]["database"] = {
            "status": "unhealthy",
            "message": f"Database connection failed: {str(e)}"
        }

    # Check OpenAI API connectivity
    try:
        from src.agents.task_agent import get_openai_client
        client = get_openai_client()

        # Try to list assistants (lightweight API call)
        client.beta.assistants.list(limit=1)

        health_status["components"]["openai_api"] = {
            "status": "healthy",
            "message": "OpenAI API connection successful"
        }
    except Exception as e:
        health_status["status"] = "degraded" if health_status["status"] == "healthy" else "unhealthy"
        health_status["components"]["openai_api"] = {
            "status": "unhealthy",
            "message": f"OpenAI API connection failed: {str(e)}"
        }

    # Determine overall status
    if health_status["status"] == "unhealthy":
        raise HTTPException(
            status_code=503,
            detail="Service unhealthy",
            headers={"X-Health-Status": "unhealthy"}
        )

    return health_status
