"""App settings loaded from env vars."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql://robustcard:dev_password_change_me@localhost:5432/robustcard"
    redis_url: str = "redis://localhost:6379/0"
    judge_provider: str = "openai"
    judge_model: str = "gpt-4o-mini"
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    secret_key: str = "change-me"
    encryption_key: str = "change-me-fernet-key"
    log_level: str = "INFO"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
