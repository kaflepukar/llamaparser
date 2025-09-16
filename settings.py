import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=os.getenv("ENV_FILE", ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # OpenAI settings
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "openai-gpt-4-1"
    OPENAI_URL: str = "https://api.openai.com/v1/chat/completions"

    # Llamaparse settings
    LLAMAPARSE_API_KEY: str = ""


settings = Settings()
