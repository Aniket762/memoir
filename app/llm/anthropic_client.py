'''
returns json schema, because downstream code needs structure (scores, scope, flags)
'''
from __future__ import annotations
import json
import re
from anthropic import AsyncAnthropic

_JSON_SLICE = re.compile(r"[\[{].*[\]}]",re.DOTALL)

def _extract_json(text:str)->str:
    m = _JSON_SLICE(text)
    return m.group(0) if m else "[]"

# TODO: Implement the abstract method here