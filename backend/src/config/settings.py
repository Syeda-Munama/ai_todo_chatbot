# import os
# from pydantic_settings import BaseSettings, SettingsConfigDict

# class Settings(BaseSettings):
#     model_config = SettingsConfigDict(env_file=".env")

#     # Application settings
#     app_name: str = "Todo Web App API"
#     debug: bool = os.getenv("DEBUG", "False").lower() == "true"
#     api_v1_prefix: str = "/api/v1"

#     # JWT settings
#     jwt_secret: str = os.getenv("JWT_SECRET", "")
#     jwt_algorithm: str = "HS256"
#     access_token_expire_minutes: int = 15  # 15 minutes for better security

#     # Database settings
#     database_url: str = os.getenv("DATABASE_URL", "sqlite:///./todo_app.db")

#     # AI/Chat settings
#     openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
#     openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "")
#     gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
#     use_openrouter: bool = os.getenv("USE_OPENROUTER", "false").lower() == "true"
#     use_gemini: bool = os.getenv("USE_GEMINI", "false").lower() == "true"
#     openrouter_base_url: str = "https://openrouter.ai/api/v1"
#     gemini_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai"

#     # CORS settings
#     allowed_origins: list = [
#         "http://localhost:3000",  # Next.js default
#         "http://localhost:3001",  # Next.js with custom port
#         "http://127.0.0.1:3000",
#         "http://127.0.0.1:3001",
#     ]

# settings = Settings()

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List, Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="forbid",   # keep strict – prevents silent bugs
        case_sensitive=False
    )

    # ---------------- App ----------------
    app_name: str = "Todo Web App API"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"

    # ---------------- JWT ----------------
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15

    # ---------------- Database ----------------
    database_url: str = "sqlite:///./todo_app.db"

    # ---------------- AI / LLM ----------------
    openai_api_key: Optional[str] = None

    # OpenRouter
    use_openrouter: bool = False
    openrouter_api_key: Optional[str] = None
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_app_name: Optional[str] = "Task Agent"
    openrouter_app_url: Optional[str] = "http://localhost:3000"

    # Gemini (OpenAI-compatible)
    use_gemini: bool = False
    gemini_api_key: Optional[str] = None
    gemini_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai"

    # ---------------- CORS ----------------
    allowed_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
    ]


settings = Settings()
