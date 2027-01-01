from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    openai_api_key: str = "demo"
    openai_model: str = "gpt-4o"

    # Open-source vision model, tried before OpenAI when a key is set (Groq's free plan by default)
    vision_api_key: str = ""
    vision_base_url: str = "https://api.groq.com/openai/v1"
    vision_model: str = "qwen/qwen3.8-27b"
    vision_reasoning_effort: str = "none"

    # Free trial
    database_url: str = "sqlite:///physiq.db"
    free_analyses: int = 1
    free_programs: int = 1
    free_chats: int = 10
    max_signups_per_ip: int = 10
    max_analyses_per_day: int = 100
    render: str = ""  # set by Render itself

    demo_mode: bool = True
    max_image_size_mb: int = 10
    allowed_origins: str = "*"

    @property
    def on_render(self) -> bool:
        return bool(self.render)

    @model_validator(mode="after")
    def _keep_emails(self):
        # Render's disk is wiped at every restart: starting without a database would lose the e-mails
        if self.on_render and self.database_url.startswith("sqlite"):
            raise ValueError("DATABASE_URL is required on Render")
        return self

    @property
    def origins(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]

    @property
    def max_image_bytes(self) -> int:
        return self.max_image_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
