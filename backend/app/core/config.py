from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# .env lives in the repo root (two levels above backend/app/core)
ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    database_url: str
    jwt_secret: str = "dev-only-change-me"
    cors_origins: str = "http://localhost:5173"
    env: str = "dev"
    gemini_api_key: str = ""

    model_config = SettingsConfigDict(env_file=str(ROOT_ENV), extra="ignore")


settings = Settings()
