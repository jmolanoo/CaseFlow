import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "CaseFlow API"
    VERSION: str = "2.1.0"
    API_V1_STR: str = "/api"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "caseflow-super-secret-key-for-jwt-signing-2026")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    ENCRYPTION_KEY: str = os.getenv("ENCRYPTION_KEY", "b3JnYW5pemF0aW9uYWwta2V5LTMyLWJ5dGVzLXNlY3JldA==")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./caseflow.db")
    CORS_ORIGINS: str = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:80,http://localhost,http://127.0.0.1:5173",
    )
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "/app/data/uploads")
    MAX_UPLOAD_MB: int = int(os.getenv("MAX_UPLOAD_MB", "5"))
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "true").lower() in ("1", "true", "yes")

    # Google OAuth 2.0 (Google Identity Services)
    GOOGLE_AUTH_ENABLED: bool = os.getenv("GOOGLE_AUTH_ENABLED", "true").lower() in ("1", "true", "yes")
    GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")

    # SMTP Email (OTP verification & password recovery)
    MAIL_HOST: str = os.getenv("MAIL_HOST", "smtp.gmail.com")
    MAIL_PORT: int = int(os.getenv("MAIL_PORT", "587"))
    MAIL_USERNAME: str = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD: str = os.getenv("MAIL_PASSWORD", "")
    MAIL_FROM: str = os.getenv("MAIL_FROM", "")
    MAIL_USE_TLS: bool = os.getenv("MAIL_USE_TLS", "true").lower() in ("1", "true", "yes")

    model_config = SettingsConfigDict(case_sensitive=True, env_file=".env", extra="ignore")


settings = Settings()
