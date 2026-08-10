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

    env: Literal["dev","test","prod"] = "dev"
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

    max_memories_per_user:int = 500
    memory__ttl_days:int =100
    recency_half_life_days:float = 30.0

    token_secret:str = "tbd"
    encrypt_at_rest:bool= False
    encryption_key:str = ""

    rate_limit_enabled:bool = True
    rate_limit_capacity:int=30
    rate_limit_refill_per_sec:float = 1.0

    idempotency_ttl_seconds:int = 86_400
    eviction_interval_seconds:int=0 # TODO: set to 3600 pre-prod
    eviction_lock_ttl_seconds:int =300

    langfuse_public_key:str = Field(default="",validation_alias="LANGFUSE_PUBLIC_KEY")
    langfuse_secret_key: str = Field(default="", validation_alias="LANGFUSE_SECRET_KEY")
    langfuse_host:str = Field(
        default="https://cloud.langfuse.com",validation_alias="LANGFUSE_HOST"
    )

    @property
    def llm_enabled(self)->bool:
        return bool(self.anthropic_api_key.strip())

    @property
    def langfuse_enabled(self)->bool:
        return bool(self.langfuse_public_key.strip() and self.langfuse_secret_key.strip())

@lru_cache
def get_settings()-> Settings:
    return Settings()