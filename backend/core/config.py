import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    APP_NAME: str = "AI Code Review API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    OPENROUTER_API_KEY: str = os.getenv("OPENROUTER_API_KEY", "")
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1/chat/completions"
    AI_MODEL: str = "meta-llama/llama-3.3-70b-instruct:free"
    AI_TEMPERATURE: float = 0.1
    AI_TOP_P: float = 0.9
    AI_MAX_TOKENS: int = 4096
    AI_TIMEOUT_SECONDS: int = 15
    AI_MAX_RETRIES: int = 2

    MAX_UPLOAD_SIZE_BYTES: int = 20 * 1024 * 1024  # 20MB
    MAX_FILE_SIZE_BYTES: int = 1 * 1024 * 1024  # 1MB
    MAX_CONTEXT_CHARS: int = 12000

    ALLOWED_EXTENSIONS: set = {".py", ".js", ".ts", ".java", ".cpp", ".c", ".go"}
    IGNORED_DIRS: set = {
        "node_modules", ".git", "dist", "build", "__pycache__",
        ".env", "venv", ".venv", "env", ".tox", ".mypy_cache",
    }

    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    MONGODB_DB_NAME: str = "code_review_app"

    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "super-secret-change-in-production")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_MINUTES: int = 1440  # 24 hours

    CONCURRENCY_LIMIT: int = 5

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
