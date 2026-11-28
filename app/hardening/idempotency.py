'''
making retried writes safe, post /events succeeds but response is lost
we handle retries with idempotency key pattern. 

Design choice for IdempotencyOutcome
1. atomically CLAIMS the key (redis SET NX is atomic)
2. if already claimed: in-progress -> 409 retry later/ completed
return the STORED original response
3. on success, stores the response under the key with TTL

'''
from __future__ import annotations
import json
from dataclasses import dataclass
from typing import Any
from redis.asyncio import Redis

_IN_PROGRESS = "__in_progress__"

@dataclass
class IdempotencyOutcome:
    is_new:bool
    in_progress:bool
    cached_response: dict| None 

class IdempotencyStore:
    def __init__(self,redis:Redis, ttl_seconds:int)->None:
        self._redis = redis
        self._ttl = ttl_seconds
    
    def _key(self, raw:str)->str:
        return f"idem:{raw}"
    
    async def begin(self,key:str) -> IdempotencyOutcome:
        redis_key = self._key(key)
         # try to claim key, atomic SET NX decides the single winner
        claimed = await self._redis.set(
            redis_key, _IN_PROGRESS, nx=True, ex=self._ttl
        )
        if claimed:
            return IdempotencyOutcome(is_new=True, in_progress=False, cached_response=None)
        
        existing = await self._redis.get(redis_key)
        if existing == _IN_PROGRESS:
            return IdempotencyOutcome(is_new=False, in_progress=True, cached_response=None)
        try:
            payload = json.loads(existing) if existing else None
        except(TypeError, ValueError):
            payload = None

        return IdempotencyOutcome(is_new=False,in_progress=False,cached_response=payload)

    async def complete(self, key:str, response:dict[str, Any])->None:
        # persist final response so future retries return it verbatim
        await self._redis.set(self._key(key), json.dumps(response),ex=self._ttl)

    async def abort(self, key:str)->None:
        # release claim if operation failed, so the client 
        # retry cleanly instead of being stuck behind a dead in-progress marker
        await self._redis.delete(self._key(key))