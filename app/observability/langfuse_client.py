from __future__ import annotations

from functools import lru_cache
from typing import TYPE_CHECKING

from app.config import get_settings

if TYPE_CHECKING:
    from langfuse import Langfuse

@lru_cache
def get_langfuse() ->"Langfuse| None":
    settings = get_settings()

    if not settings.langfuse_enabled:
        return None

    from langfuse import Langfuse

    return Langfuse(
        public_key=settings.langfuse_public_key,
        secret_key=settings.langfuse_secret_key,
        host=settings.langfuse_host
    )

def shutdown_langfuse()->None:
    '''
    flush any buffered events on shutdown so nothing is lost
    '''
    client = get_langfuse()
    if client is not None:
        client.flush()