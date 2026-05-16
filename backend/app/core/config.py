from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    gemini_api_key: str = ""
    tavily_api_key: str = ""
    serpapi_key: str = ""
    supabase_url: str = ""
    supabase_service_key: str = ""
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000,http://127.0.0.1:3000"
    gemini_model: str = "gemini-2.5-flash"
    storage_path: str = "./storage"

    # Scalability
    database_url: str = ""  # default: sqlite under storage_path
    redis_url: str = ""
    worker_mode: str = "embedded"  # embedded | external
    max_workers: int = 2
    rate_limit_per_minute: int = 60
    job_timeout_seconds: int = 600
    presentations_page_size: int = 20
    presentations_page_size_max: int = 100

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def resolved_database_url(self) -> str:
        if self.database_url:
            return self.database_url
        return f"sqlite:///{self.storage_path}/app.db"

    @property
    def use_redis_queue(self) -> bool:
        return bool(self.redis_url.strip())

    @property
    def use_external_worker(self) -> bool:
        return self.worker_mode.lower() == "external"


@lru_cache
def get_settings() -> Settings:
    return Settings()
