"""Pure ASGI middleware: one trace id per request, echoed in the X-Request-ID header."""

import re
import uuid
from typing import Final

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.constants import REQUEST_ID_HEADER, REQUEST_ID_PATTERN, TRACE_ID_STATE_KEY

HTTP_SCOPE: Final = "http"
RESPONSE_START: Final = "http.response.start"
_REQUEST_ID_RE: Final = re.compile(REQUEST_ID_PATTERN)


class RequestContextMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != HTTP_SCOPE:
            await self.app(scope, receive, send)
            return
        trace_id = incoming_request_id(scope) or uuid.uuid4().hex
        scope.setdefault("state", {})[TRACE_ID_STATE_KEY] = trace_id

        async def send_with_trace_id(message: Message) -> None:
            if message["type"] == RESPONSE_START:
                headers = MutableHeaders(scope=message)
                if REQUEST_ID_HEADER not in headers:
                    headers.append(REQUEST_ID_HEADER, trace_id)
            await send(message)

        await self.app(scope, receive, send_with_trace_id)


def incoming_request_id(scope: Scope) -> str | None:
    """Reuse a caller's request id only when it is safe to echo back."""
    value = Headers(scope=scope).get(REQUEST_ID_HEADER)
    return value if value and _REQUEST_ID_RE.fullmatch(value) else None
