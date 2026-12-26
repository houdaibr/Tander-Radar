from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    database_url: str
    ollama_url: str = "http://localhost:11434"
    embedding_model: str = "bge-m3"
    embedding_size: int = 1024
    llm_base_url: str = "http://localhost:11434/v1"
    llm_api_key: str = "ollama"
    llm_model: str = "qwen2.5:3b-instruct"


@lru_cache
def get_settings() -> Settings:
    return Settings()
