from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "AI Engineer 60"
    environment: Literal["development", "test", "production"] = "development"
    debug: bool = True
    secret_key: str = "change-me-in-production-ai-engineer-60"
    access_token_minutes: int = 60 * 24 * 7
    cookie_name: str = "ae60_session"
    cookie_secure: bool = False
    cookie_samesite: str = "lax"

    database_url: str = "sqlite:///./ai_engineer_60.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Content / course
    course_start_date: str = "2026-12-10"
    course_end_date: str = "2027-01-30"
    mastery_threshold: float = 0.75
    require_email_verification: bool = False
    app_base_url: str = "http://localhost:5173"

    # AI provider: auto | gemini | openai | local
    ai_provider: str = "auto"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    openai_api_key: str = ""
    openai_base_url: str = "https://api.openai.com/v1"
    openai_model: str = "gpt-4o-mini"
    ai_timeout_seconds: float = 45.0

    # Code execution: judge0 | local
    execution_provider: str = "judge0"
    judge0_url: str = "https://ce.judge0.com"
    judge0_api_key: str = ""
    judge0_python_id: int = 71
    execution_timeout_seconds: int = 12
    allow_local_execution: bool = False
    code_daily_quota: int = 120
    ai_daily_quota: int = 150
    max_output_chars: int = 12000

    # Google OAuth (Web client credentials from Google Cloud Console)
    google_client_id: str = ""
    google_client_secret: str = ""
    google_redirect_uri: str = ""
    admin_emails: str = ""

    # Seed accounts. Disable in production so demo/admin credentials are public-only.
    seed_accounts: bool = True
    seed_admin_email: str = "admin@aiengineer60.dev"
    seed_admin_password: str = "AdminPass123!"
    seed_demo_email: str = "demo@aiengineer60.dev"
    seed_demo_password: str = "DemoPass123!"
    seed_demo_data: bool = True

    # SMTP (optional; verification token is returned in dev when unconfigured)
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "no-reply@aiengineer60.dev"

    @field_validator("database_url")
    @classmethod
    def _normalize_postgres_url(cls, value: str) -> str:
        if value.startswith("postgresql://"):
            return value.replace("postgresql://", "postgresql+psycopg://", 1)
        return value

    @property
    def cors_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def google_configured(self) -> bool:
        return bool(self.google_client_id and self.google_client_secret)

    @property
    def google_redirect_url(self) -> str:
        if self.google_redirect_uri:
            return self.google_redirect_uri
        return f"{self.app_base_url.rstrip('/')}/api/auth/google/callback"

    @property
    def admin_email_list(self) -> set[str]:
        return {item.strip().lower() for item in self.admin_emails.split(",") if item.strip()}

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def execution_is_secure_remote(self) -> bool:
        return self.execution_provider == "judge0" and bool(self.judge0_url)


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
