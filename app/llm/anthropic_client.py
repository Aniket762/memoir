'''
returns json schema, because downstream code needs structure (scores, scope, flags)
'''
from __future__ import annotations
import json
import re
from anthropic import AsyncAnthropic

from app.llm.base import ConsolidationResult, ExtractedFact, LLMClient
from app.models.schemas import RewriteRequest
from app.observability.langfuse_client import get_langfuse
from app.observability.logging import get_request_id

_JSON_SLICE = re.compile(r"[\[{].*[\]}]",re.DOTALL)

def _extract_json(text:str)->str:
    m = _JSON_SLICE(text)
    return m.group(0) if m else "[]"

class AnthropicLLM(LLMClient):
    def __init__(self, api_key:str,model:str)->None:
        self._client = AsyncAnthropic(api_key=api_key)
        self._model = model 

    async def _complete(
            self, system:str, user:str, max_tokens:int=1024,
            *, name:str, str="llm"
    )->str:
        lf = get_langfuse()
        if lf is None:
            resp = await self._client.messages.create(
                model=self._model,
                max_tokens = max_tokens,
                system = system,
                messages = [{"role":"user","content":user}],
            )
            return "".join(block.text for block in resp.content if block.type == "text")

        with lf.start_as_current_observation(
            name = name, 
            model=self._model,
            input={"system":system,"user":user},
            metadata={"request_id":get_request_id()},
        ) as gen:
            resp = await self._client.messages.create(
                model=self._model,
                max_tokens=max_tokens,
                system = system,
                messages= [{"role":"user","content":user}],
            )

            text = "".join(block.text for block in resp.content if block.type=="text")

            gen.update(
                output=text,
                usage_details={
                    "input": resp.usage.input_tokens,
                    "output": resp.usage.output_tokens
                },
            )
            return text

    async def extract_memories(self, transcript)->list[ExtractedFact]:
        system=(
            "You extract durable, user-specific memories from a chat transcript"
            "Keep ONLY stable facts about the USER: preferences, identity, goals,"
            "relationships, constraints. Ignore small talk and the assistant's own"
            "words. Each memory must be atomic and self-contained (eg. 'User is)"
            "vegetarian). Return ONLY a JSON array; each item:"
            '{"content": str, "importance":0..1, "confidence":0..1}'
            '"access_scope":"personal.<topic>|"work.<topic>", "tags":[str]"'
            "If nothing durable, return []"
        )
        raw = await self._complete(system,transcript,name="extract_memories")
        try:
            data = json.loads(_extract_json(raw))
            return [ExtractedFact(**item) for item in data]
        except (json.JSONDecodeError,TypeError,ValueError):
            # never let one bad extraction abort an ingest batch
            return []

    async def reformulate_query(self, query:str)->str:
        system=(
            "You write a SHORT context brief for another AI. Use ONLY the provided"
            "facts; never invent details. 2-4 sentences max. If no facts, say so."
        )
        out = await self._complete(system,query,max_tokens=128,name="reformulate_query")
        return out.strip() or query

    async def synthesize_brief(self, query, facts)->str:
        system = (
            "You write a SHORT context brief for another AI. Use ONLY the provided"
            "facts; never invent details. 2-4 sentences max. If no facts, say so"
        )
        user = f"Query:{query}\nFacts:\n" + "\n".join(f"-{f}" for f in facts)
        return (await self._complete(system,user, max_tokens=256, name="synthesize_brief")).strip()

    async def consolidate(self, contents)->ConsolidationResult:
        system = (
            "Merge these near-duplicate memories into ONE clean, atomic fact"
            "If they CONTRADICT, eg. old vs new city, keep the NEWEST and set"
            'is_contradiction true. Return ONLY JSON:'
            '{"merged_content":str, "is_contradiction":bool}'
        )
        user =  "\n".join(f"-{c}" for c in contents)
        raw = await self._complete(system, user, max_tokens=256, name="consolidate")
        try:
            data = json.loads(_extract_json(raw))
            return ConsolidationResult(**data)
        except (json.JSONDecodeError,TypeError,ValueError):
            return ConsolidationResult(
                merged_content=max(contents,key=len) if contents else "",
                is_contradiction=False
            )

    async def score_importance(self, content)->float:
        system = (
            "Rate how DURABLE and significant this memory is for personalizing"
            "future AI conversations, as a single number 0->1. 1=long-lived"
            "identity/preference;0=ephemeral trivia. Return ONLY the number"
        )
        raw = (await self._complete(system,content,max_tokens=8,name="score_importance")).strip()
        try:
            return max(0.0,min(1.0,float(re.findall(r"[0-9]*\.?[0-9]+",raw)[0])))
        except (IndexError,ValueError):
            return 0.5 # neutral default 

    async def extract_entities(self, content)->list[str]:
        system = (
            "List the salient entitie (people, places, organizations,topics) in"
            "this memory. Return ONLY a JSON array of short strings, eg"
            '["United","Tokyo"]. Empty array if none'
        )
        raw = await self._complete(system,content,max_tokens=128, name="extract_entities")
        try:
            data = json.loads(_extract_json(raw))
            return [str(x) for x in data][:8] #cap to avoid runaway edges
        except (json.JSONDecodeError,TypeError,ValueError):
            return []

    async def rewrite_ask(self, req:RewriteRequest)->dict | None:
        system = (
            """
            You help a non-technical person get a better answer from an AI app
            Rewrite their short, informal ask into one clear, complete request IN
            """
            f"THE LANGUAGE '{req.output_language}'. Weave in ONLY the provided facts"
            """
            that genuinely help this ask; never mention a fact that doesn't.
            Never include a fact marked senitive - list its id under needs_confirm
            instead. Keep the user's intent; add nothing they did not say or that is 
            not in the facts.Return ONLY JSON:
            """
            '{'
            '"goal":str,"improved_ask":str, "context_used":[fact ids],'
            '"needs_confirm":[fact ids], "constraints":[str],'
            '"output_format":str, "detected_lang": "ISO-639-1"'
            '}'
        )
        facts = "\n".join(
            f'- id = {f.id} scope = {f.scope} sensitive={str(f.sensitive).lower()}: "{f.label}"'
            for f in req.facts
        ) or "- (none)"
        user = (
            f"App the user is typing into: {req.host_app}\n"
            f"Language hint : {req.lang_hint or 'auto'}\n"
            f"User said : {req.text}\n"
            f"Facts about the user: \n{facts}"
        )
        raw = await self._complete(system,user, max_tokens=512, name="rewrite_ask")
        try:
            data = json.loads(_extract_json(raw))
            return data if isinstance(data, dict) and "improved_ask" in data else None
        except (json.JSONDecodeError, TypeError,ValueError):
            return None
