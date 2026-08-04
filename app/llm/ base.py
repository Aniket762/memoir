'''
instead of calling anthropic sdk directly, engine depends on abstract LLMClient
'''
from __future__ import annotations
from abc import ABC, abstractmethod
from pydantic import BaseModel,Field

class ExtractedFact(BaseModel):
    '''one atomic memory the extractor proposes from a conversation'''
    content: str
    importance: float = Field(ge=0.0,le=1.0,default=0.5)
    confidence:float = Field(ge=0.0,le=1.0,default=0.7)
    access_scope: str = "personal.general"
    tags: list[str] = Field(default_factory=list)

class ConsolidationResult(BaseModel):
    '''outcome of merging a duplicate/contradictory cluster into one fact'''
    merged_content: str
    is_contradiction:bool=False

class LLMClient(ABC):
    @abstractmethod
    async def extract_memories(self,transcript:str)-> list[ExtractedFact]:
        'turn conversation transcript into atomic, durable facts'

    @abstractmethod
    async def reformulate_query(self, query:str)-> str:
        'rewrite a user query into a retrieval friendly form'

    @abstractmethod
    async def synthesize_brief(self,query:str, facts:list[str])-> str:
        'compose short context brief from top retrieved facts'

    @abstractmethod
    async def consolidate(self, contents:list[str])-> ConsolidationResult:
        'merge cluster of near-duplicate/related facts'

    @abstractmethod
    async def source_important(self,content:str)->float:
        'rate significance of a memory'

    @abstractmethod
    async def extract_entities(self, content:str)->list[str]:
        'segregate entities from memory like, people, places, org, topics'