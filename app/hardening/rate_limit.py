'''
token bucket rate limiting, per user

why lua?
lua script runs inside Redis on its single-threaded execution engine
better rtt + avoid race 
'''
from __future__ import annotations
from dataclasses import dataclass
from redis.asyncio import Redis

def refill_tokens(
        tokens: float, last_ts:float, now:float, refill_per_sec:float, capacity:float
)->float:
    '''
    tokens accumulate linearly at `refill_per_sec`, with max `capacity`
    '''
    elapsed = max(0.0,now-last_ts)
    return min(capacity, tokens+elapsed*refill_per_sec)

# redis backed limiter
_LUA = """
local tokens = tonumber(redis.call('HGET', KEYS[1], 'tokens'))
local last = tonumber(redis.call('HGET', KEYS[1], 'ts'))
local now = tonumber(ARGV[1])
local rate = tonumber(ARGV[2])
local cap = tonumber(ARGV[3])

if tokens == nil or last == nil then
  tokens = cap
  last = now
end

local elapsed = math.max(0, now - last)
tokens = math.min(cap, tokens + elapsed * rate)

local allowed = 0
local retry = 0

if tokens >= 1 then
  tokens = tokens - 1
  allowed = 1
else
  retry = (1 - tokens) / rate
end

redis.call('HSET', KEYS[1], 'tokens', tokens, 'ts', now)
redis.call('EXPIRE', KEYS[1], math.ceil(cap / rate) + 1)

return {allowed, tostring(retry)}
"""

@dataclass
class RateLimitResult:
    allowed: bool
    retry_after: float

class RateLimiter:
    # Per-identity token bucket, one instance can server many users
    def __init__(self, redis: Redis, capacity:float, refill_per_sec:float)->None:
        self._redis = redis
        self._capacity = capacity
        self._rate = refill_per_sec

    async def check(self, identity:str, *, now:float)->RateLimitResult:
        # spend one token for identity, now injected for testing
        key = f"ratelimit:{identity}"
        allowed, retry = await self._redis.eval(
            _LUA,1, key, now, self._rate, self._capacity
        )
        return RateLimitResult(allowed=bool(int(allowed)), retry_after=float(retry))

        