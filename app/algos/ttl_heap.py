'''
time to live min-heap for expiring stale memories

using reaped for lazy deletion, delete only when memory is at top.

TC: O(klogn) -> poping expired
'''
from __future__ import annotations

import heapq
from dataclasses import dataclass,Field

@dataclass(order=True)
class _Entity:
    expire_at:float
    memory_id: str=Field(compare=False)

class TTLHeap:
    def __init__(self) -> None:
        self._heap: list[_Entity]=[]
        self._reaped: set[str] = set()

    def push(self, memory_id:str, expire_at:float)-> None:
        heapq.heappush(self._heap,_Entity(expire_at,memory_id))

    def peek_next_expiry(self)->float|None:
        return self._heap[0].expire_at if self._heap else None

    def pop_expired(self,now:float)->list[str]:
        expired:list[str]=[]
        while self._heap and self._heap[0].expire_at<=now:
            entry = heapq.heappop(self._heap)
            if entry.memory_id in self._reaped:
                continue #lazy delete duplicate
            self._reaped.add(entry.memory_id)
            expired.append(entry.memory_id)
        return expired
        