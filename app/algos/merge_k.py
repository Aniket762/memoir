'''
merge k already sorted lists into one sorted stream

Read path gathers from vector search, graph expansion, cache, each already sorted.
To combine the lists without resorting, we push head of each list to heap.

TC: O(Mlogk)
''' 
from __future__ import annotations

import heapq
from collections.abc import Callable, Sequence
from typing import TypeVar

T = TypeVar("T")

def merge_k_sorted(lists:Sequence[T], key: Callable[[T,float]], descending:bool=True)->list[T]:
    sign = -1.0 if descending else 1.0

    # sort_value, list_index, elem_index, item
    heap: list[tuple[float,int,int,T]]=[]
    for list_index,sorted_list in enumerate(lists):
        if sorted_list:
            first_item = sorted_list[0]
            heapq.heappush(heap, (sign*key(first_item)),list_index,0,first_item)

    merged:list[T]=[]

    while heap:
        _,list_index,item_index,item = heapq.heappop(heap)
        merged.append(item)
        next_index = item_index+1
        source_list = lists[list_index]
        if next_index < len(source_list):
            next_item = source_list[next_index]
            heapq.heappush(heap, (sign*key(next_index),list_index,next_index,next_item))
    return merged