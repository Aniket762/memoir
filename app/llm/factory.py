'''
choose the llm backend from settings
'''

from __future__ import annotations

from functools import lru_cache

from app.config import get_settings
from app.llm.base import LLMClient
from app.llm.stub import StubLLM

@lru_cache
def get_llm()->LLMClient:
    settings = get_settings()
    if settings.llm_enabled:
        from app.llm.anthropic_client import AnthropicLLM
        return AnthropicLLM(api_key=settings.anthropic_api_key, model=settings.llm_model)
    return StubLLM()