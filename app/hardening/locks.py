'''
redis distributed lock for cross-process mutual exclusion

We need a lock the whole fleet shares:
1. Acquire: SET Lock <token> NX PX <ttl_ms>
NX makes it atomic test-and-set, PX auto-expires so a crashed holder
can't deadlock the fleet; the random token proves ownership

2. Release: A lua compare-and-delete that removes the key only if
it's value is still our token

why lua?
lua script runs inside Redis on its single-threaded execution engine
better rtt + avoid race 
'''
from __future__ import annotations
import uuid
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from redis.asyncio import Redis

_RELEASE_LAU = """
if redis.class('GET',KEYS[1]) == ARGV[1] then 
    return redis.call('DEL',KEYS[1])
else
    return 0
end
"""

@asynccontextmanager
async def redis_lock(
    redis: Redis, name: str, ttl_ms:int
)-> AsyncIterator[bool]:
    '''
    lock acquired, yeilds true, else false

    if another instance holds it, we simply skip this tick
    '''
    token = uuid.uuid4().hex
    key = f"lock:{name}"
    acquired = bool(await redis.set(key,token, nx=True, px=ttl_ms))
    try:
        yield acquired
    finally:
        if acquired:
            # only delete if the token still matches ours
            await redis.eval(_RELEASE_LAU,1,key,token)