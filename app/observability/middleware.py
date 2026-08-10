'''
One ASGI middleware for request id + timing + logs + metric.
Acts s the single choke point every request passes through

Echo back the id as 'X-Request-ID' response header. 
'''

from __future__ import annotations

import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.observability.logging import get_request_id, set_request_id
from app.observability.metrics import metrics

_LOGGER = __import__("logging").getLogger("memoir.access")

class ObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request:Request, call_next)->Response:
        request_id= request.headers.get("x-request-id") or uuid.uuid4().hex
        set_request_id(request_id)

        route = request.url.path
        start = time.perf_counter()
        status = 500

        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            duration = time.perf_counter()-start 
            metrics.observe_request(route,request.method,status,duration)
            _LOGGER.info(
                "request",
                extra ={
                    "extra":{
                        "method": request.method,
                        "path":route,
                        "status":status,
                        "duration_ms": round(duration*1000,2)
                    }
                }
            )

            if "response" in locals():
                response.headers["X-Request-ID"] = get_request_id()