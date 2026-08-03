# for testing
from __future__ import annotations
from typing import Any

from app.adapter.base import CaptureAdapter
from app.models.schemas import MemoryEvent, Role

# test data for extraction, scoping, graph ranking 
_SAMPLE_TURNS: list[tuple[Role,str]]=[
    (Role.user, "Hi! I am planning a trip next month"),
    (Role.assistant, "Exciting! Where you headed?"),
    (Role.user,"I'm flying to Tokyo. I always prefer a window seat"),
    (Role.assistant,"Noted.Any meal preference for the flight?"),
    (Role.user, "I'm non-vegetarian, so please book a non-vegetarian meal"),
    (Role.assistant,"Also I fly Indigo a lot and I'm a frequent flyer with them"),
    (Role.assistant,"Great! I'll keep Indigo and non-vegeterian in mind"),
    (Role.user,"By the way, I recently moved from Durgapur to Bangalore")
]

class FakeAdapter(CaptureAdapter):
    source_name="fake"

    def to_events(self, payload:Any, user_id:str)->list[MemoryEvent]:
        return[
            MemoryEvent(
                user_id=user_id,
                source=self.source_name,
                role=role,
                text=text,
                thread_id="sample-thread",
            )
            for role, text in _SAMPLE_TURNS
        ]
        