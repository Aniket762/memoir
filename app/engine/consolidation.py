'''
collapse a duplicate cluster into one canonical fact

merging is a language task (paraphrase + negotiation) tha rules
can't do reliably so we use LLM
'''

from __future__ import annotations
from dataclasses import dataclass
from app.llm.base import LLMClient

@dataclass 
class ClusterDecision:
    canonical_content: str
    is_contradiction: bool

async def consolidate_cluster(llm:LLMClient, contents:list[str]) -> ClusterDecision:
    "merge a cluster's texts into one canonical fact using llm"
    if len(contents)==1:
        return ClusterDecision(canonical_content=contents[0],is_contradiction=False)
    result = await llm.consolidate(contents)

    return ClusterDecision(
        canonical_content=result.merged_content or max(contents,key=len),
        is_contradiction= result.is_contradiction
    )