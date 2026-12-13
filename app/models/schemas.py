'''
Shared pydantic models passed between layers

Seperate from orm, API contract can stay stable even if we change how data is physically stored.
'''

from __future__ import annotations
from datetime import datetime,timezone
from enum import Enum

from pydantic import BaseModel,Field

def _utcnow()-> datetime:
    return datetime.now(timezone.utc)

class Role(str,Enum):
    user = "user"
    assistant="assistant"

class MemoryEvent(BaseModel):
    '''
    one capture msg from any source. 
    Engine later reads batches of events to extract memory facts
    '''
    user_id: str
    source:str = Field(description="chatgpt-web, claude-api,sdk:acme")
    role:Role
    text:str
    timestamp: datetime = Field(default_factory=_utcnow)
    thread_id: str | None = None 

class Memory(BaseModel):
    '''
    what engine stores after extraction
    keeping facts small and single-purpose makes them
    - dedup
    - supersede
    - retrieve better
    - embeddings/graph steps work per-fact

    embedding vector lives in qdrant, we can join by id when required
    '''
    id:str
    user_id: str
    content: str
    importance:float=0.5 # required for eviction policy
    confidence:float=0.7
    created_at:datetime=Field(default_factory=_utcnow)
    last_used_at:datetime=Field(default_factory=_utcnow)
    use_count:int=0
    source_events:list[str]= Field(default_factory=list)
    tags:list[str] = Field(default_factory=list)
    access_scope:str = "personal.general"
    superseded_by: str | None = None 


class MemoryGrant(BaseModel):
    '''
    a scoped, revocable permission a user gives to an agent/app
    '''
    grant_id:str
    user_id: str
    grantee: str
    scopes:list[str] = Field(default_factory=list)
    expires_at:datetime | None = None
    revoked:bool = False

class IngestRequest(BaseModel):
    events: list[MemoryEvent]

class IngestResponse(BaseModel):
    extracted: list[Memory]
    skipped_duplicates:int=0

class RecallRequest(BaseModel):
    # payload for post /recall - 'what do you know about X?'
    user_id: str
    query: str
    top_k:int = 6

class ScoreMemory(BaseModel):
    '''
    memory plus scores to explain the ranking. component scores on basis of:
    - vector similarity
    - graph centrality
    - fused rank
    '''
    memory:Memory
    vector_score:float
    graph_score:float
    fused_score:float

class RecallResponse(BaseModel):
    query: str
    reformulated_query: str
    brief: str 
    memories: list[ScoreMemory] # evidence behind the brief

# cloud fallback for on-device ask structure

class RewriteFact(BaseModel):
    id:str 
    label: str 
    scope: str = "general"
    sensitive:bool = False

class RewriteRequest(BaseModel):
    text: str
    host_app: str = "Unkown app"
    output_language: str = "en"
    lang_hint: str | None = None
    facts : list[RewriteFact] = Field(default_factory=list)

class RewriteResponse(BaseModel):
    goal: str
    improved_ask:str 
    context_used: list[str] # fact ids actually used in the ask
    needs_confirm: list[str] # sensitive fact ids 
    constraints: list[str] = Field(default_factory=list)
    output_format: str = ""
    detected_lang: str = "en"
    tier: str = "cloud"
