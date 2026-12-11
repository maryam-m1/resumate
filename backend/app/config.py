from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "resumate"

    jwt_secret: str = ""
    jwt_expire_minutes: int = 1440

    groq_api_key: str = ""
    groq_model: str = "openai/gpt-oss-120b"
    groq_structured_method: str = "json_schema"
    groq_input_price_per_million: float = 0.15
    groq_output_price_per_million: float = 0.60

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    adzuna_app_id: str = ""
    adzuna_app_key: str = ""

    frontend_origins: str = "http://localhost:5173"
    ai_requests_per_minute: int = 10

    @property
    def origin_list(self) -> list[str]:
        return [origin.strip().rstrip("/") for origin in self.frontend_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
