'''
adapter produce unified memoryEvent but the llm extractor works best
on readable transcript grouped by thread and ordered in time. 

grouping by thread preserves context, sorting by time contradiction handling downstream
'''
from __future__ import annotations
from collections import defaultdict
from app.models.schemas import MemoryEvent

def group_by_thread(events:list[MemoryEvent])->dict[str,list[MemoryEvent]]:
    '''
    bucket events by thread_id, each bucket sorted oldest first
    events w/o thread_id are grouped under the sentinel(no_thread), 
    so they are still processed rather than being dropped
    '''
    buckets: dict[str,list[MemoryEvent]] = defaultdict(list)
    for event in events:
        buckets[event.thread_id or "_no_thread"].append(event)
    for timestampId in buckets:
        buckets[timestampId].sort(key= lambda event:event.timestamp)
    return dict(buckets)

def to_transript(events: list[MemoryEvent])-> str:
    return "\n".join(f"{event.role.value}: {event.text}" for event in events)