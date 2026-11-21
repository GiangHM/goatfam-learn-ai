from functools import lru_cache
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from pathlib import Path

ENV_FILE = Path(__file__).parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )

    openai_api_key: SecretStr
    openai_model: str = "gpt-4o"

    flower_api_base_url: str = "http://flowershop-uat.goatfam.com/api/FlowerEshop"
    flower_api_verify_ssl: bool = True

    max_image_bytes: int = 5 * 1024 * 1024

@lru_cache()
def get_settings() -> Settings:
    return Settings()