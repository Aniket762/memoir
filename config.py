from __future__ import annotations
from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="MEMOIR_",
        extra="ignore",
        case_sensitive= False,
    )

    env = Literal["dev","test","prod"] = "dev"
    log_level:str = "INFO"

    database_url: str = "postgresql+psyncopg://memoir:memoir@localhost:5432/memoir"
    redis_url: str = "redis://localhost:6379/0"

    qdrant_url:str = "http://localhost:6333"
    qdrant_collection: str = "memoir_memories"

    anthropic_api_key: str = Field(default="",validation_alias="ANTHROPIC_API_KEY")
    llm_model:str = "claude-3-5-haiku-latest"

    embedding_provider:Literal["fastembed","stub"]="fastembed"
    embedding_model:str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dim:int = 384

    @property
    def llm_enabled(self)->bool:
        return bool(self.anthropic_api_key.strip())

@lru_cache
def get_settings()-> Settings:
    return Settings()