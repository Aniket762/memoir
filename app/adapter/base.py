'''
turns source's native payload into a list of MemoryEvents

using adapter pattern makes adding a new platform one small class, with zero changes
in normalization, extraction or storage
'''
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any

from app.models.schemas import MemoryEvent

class CaptureAdapter(ABC):
    '''
    translate source-specific payload into normalized memoryEvents
    '''
    source_name:str = "unkown"

    @abstractmethod
    def to_events(self, payload:Any,user_id:str)-> list[MemoryEvent]:
        '''
        convert one source payload into a list of memoryEvents
        '''