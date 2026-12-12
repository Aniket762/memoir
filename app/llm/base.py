'''
llm interface every genai step programs against

four methods, one per genai step:
1. extract_memories : chat turns -> atomic, durable facts
2. reformulate_query: messy question -> clean retrieval query
3. synthesize_brief: top memories -> a short context para
4. consolidate: duplicate cluster -> one merged fact (+ contradiction)
'''

from __future__ import annotations
from abc import ABC, abstractclassmethod
from typing import TYPE_CHECKING

from pydantic import BaseModel, Field 

if TYPE_CHECKING:
    from app.models.schemas import RewriteRequest 

class ExtractedFact(BaseModel):
    '''
    one atomic memory the extractor proposes from a conversation
    '''
    content: str
    importance: float = Field(ge=0.0,le=1.0,default=0.5)
    confidence: float = Field(ge=0.0,le=1.0,default=0.7)
    access_scope:str = "personal.general"
    tags: list[str] = Field(default_factory=list)

class ConsolidationResult(BaseModel):
    '''
    outcome of merging a duplicate/contradictory cluster into one fact
    '''
    merged_content:str
    is_contradiction:bool = False

class LLMClient(ABC):
    '''
    Absctract async LLM used by all GenAI steps
    '''
    @abstractclassmethod
    async def extract_memories(self,transcript:str)->list[ExtractedFact]:
        '''
        turn a conversation transcript into atomic, durable facts
        '''

    @abstractclassmethod
    async def reformulate_query(self,query:str)->str:
        '''
        rewrite a user query into retrieval-friendly form
        '''

    @abstractclassmethod
    async def synthesize_brief(self, query:str, facts:list[str])->str:
        '''
        compose a short context brief from top retrieved facts
        '''

    @abstractclassmethod
    async def consolidate(self, contents:list[str]) -> ConsolidationResult:
        '''
        merge a cluster of near-duplicate/related facts into one clean fact
        '''

    @abstractclassmethod
    async def score_importance(self,content:str)->float:
        '''
        rate how durable or signifact a memory is, 0->1
        '''

    @abstractclassmethod
    async def extract_entities(self, content:str)->list[str]:
        '''
        pull entities, [people,places,orgs,topics] from a memory
        '''

    @abstractclassmethod
    async def rewrite_ask(self, req:RewriteRequest)->dict|None:
        '''
        cloud fallback
        basically turn 'what the user said' to 'what AI needed to hear'
        '''