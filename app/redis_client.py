'''
Cache used for frequently recalled memory briefs, 
avoid recomputing embeddings + graph walks for repeated queries

Creates a single connection pool per process
'''
from __future__ import annotations
from redis.asyncio import Redis
from app.config import get_settings

_settings = get_settings()

redis_client:Redis = Redis.from_url(
    _settings.redis_url,
    decode_responses=True
)

async def get_redis()-> Redis:
    return redis_client #shared async redis client