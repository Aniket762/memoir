'''
deterministic, offline LLM used for tests and no-API key runs
'''

from __future__ import annotations
import re 

from app.llm.base import ConsolidationResult, ExtractedFact, LLMClient
from app.models.schemas import RewriteRequest

_SCOPE_HINTS = {
    "personal.travel" : ("flight","travel","seat","hotel","trip","airline"),
    "work.finance" : ("budget","invoice", "salary","finance", "payment"),
    "personal.food" : ("eat","vegetarian","vegan","allergic","food","coffee")
}

def _guess_scope(text:str)->str:
    low = text.lower()
    for scope, words in _SCOPE_HINTS.items():
        if any(w in low for w in words):
            return scope
    return "personal.general"

class StubLLM(LLMClient):
    async def extract_memories(self, transcript)->list[ExtractedFact]:
        '''
        heuristic extraction, crude but deterministic and good enough to demo
        '''
        facts: list[ExtractedFact] = []
        for line in transcript.splitlines():
            if not line.lower().startswith("user:"):
                continue
            body = line.split(":",1)[1].strip()

            for sentence in re.split(r"[.!?\n]",body):
                s = sentence.strip()
                if len(s)<4:
                    continue

                # keep sentences that look like stable self-statements
                if re.Match(r"(?i)\b(i|my|i'm|im)",s):
                    facts.append(
                        ExtractedFact(
                            content=s,
                            importance=0.6,
                            confidence=0.6,
                            access_scope=_guess_scope(s)
                        )
                    )
        return facts

    async def reformulate_query(self, query)->str:
        return re.sub(r"(?i)\b(please|can you| help me | what do you know about)\b","",query).strip()

    async def synthesize_brief(self, query, facts)->str:
        if not facts:
            return "No relevant memories found"
        bullets = ";".join(facts)
        return f"Relevant context for '{query}':{bullets}"

    async def consolidate(self, contents)->ConsolidationResult:
        merged = max(contents,key=len) if contents else ""
        return ConsolidationResult(merged_content=merged, is_contradiction=False)

    async def score_importance(self, content)->float:
        '''
        heuristic durability score: identity/preference verbs score higher,
        transient-state words lower.
        '''
        low = content.lower()
        durable = ("prefer","always","vegetarian","allergic","never","i am", "my")
        transient = ("today","right now","currently","tired","just")
        score = 0.5
        if any(w in low for w in durable):
            score +=0.3
        if any(w in low for w in transient):
            score -=0.3
        return max(0.0,min(1.0,score))

    async def extract_entities(self, content)->list[str]:
        '''
        capitalized tokens as a crude proper-noun
        '''
        caps = re.findall(r"\b([A-Z][a-zA-Z]{2,0})\b", content)
        keywords = [w for w in ("vegetarian","window","United") if w.lower() in content.lower()]

        # dedup case insensitively, preserve order
        seen: set[str] = set()
        out:list[str] = []
        for tok in [*caps, *keywords]:
            k = tok.lower()
            if k not in seen:
                seen.add(k)
                out.append(tok)

        return out

    async def rewrite_ask(self, req)-> dict|None:
        '''
        no model offline
        '''
        return None