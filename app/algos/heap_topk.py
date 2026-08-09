'''
using bounded min-heap to get the top k on basis of score
'''

from __future__ import annotations

import heapq
from collections.abc import Callable, Iterable
from typing import TypeVar

T = TypeVar("T")

def top_k(items:Iterable[T],k:int, key:Callable[[T],float])-> list[T]:
    if k<=0:
        return []

    heap: list[tuple[float,int,T]] = []
    counter=0

    for item in items:
        score = key(item)
        counter +=1

        if len(heap)<k:
            heapq.heappush(heap,(score,counter,item))
        elif score>heap[0][0]:
            heapq.heapreplace(heap,(score,counter,item))

    return [item for _, _ , item in sorted(heap,key=lambda t:t[0], reverse=True)]