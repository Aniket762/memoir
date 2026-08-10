'''
structured JSON logging with request correlation ids, to turn
data into queryable data.

id lives in contextVar, similar to async-safe equivalent of local thread storage.
'''

from __future__ import annotations

import json
import logging
import sys
from contextvars import ContextVar

_request_id: ContextVar[str] = ContextVar("request_id",default="-")

def set_request_id(value:str)->None:
    _request_id.set(value)

def get_request_id()->str:
    return _request_id.get()

class JSONFormatter(logging.Formatter):
    def format(self, record:logging.LogRecord)->str:
        payload = {
            "ts": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "logger":record.name,
            "msg":record.getMessage(),
            "request_id": get_request_id()
        }

        extra = getattr(record,"extra",None)

        if isinstance(extra,dict):
            payload.update(extra)


        if record.exc_info:
            payload["exc"] = self.formatException(record.exc_info)

        return json.dumps(payload, default=str)

def setup_logging(level:str="INFO")->None:
    root = logging.getLogger()
    root.setLevel(level.upper())

    # removing handlers to avoid double logging
    for h in list(root.handlers):
        root.removeHandler(h)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    root.addHandler(handler)

