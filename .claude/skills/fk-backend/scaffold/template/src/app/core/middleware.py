"""Pure ASGI middleware: request trace ids and security response headers."""

import re
import uuid
from typing import Final

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.constants import (
    HSTS_HEADER,
    HSTS_VALUE,
    REQUEST_ID_HEADER,
    REQUEST_ID_PATTERN,
    SECURITY_HEADERS,
    TRACE_ID_STATE_KEY,
)
from app.core.logging import trace_id_var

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

        token = trace_id_var.set(trace_id)
        try:
            await self.app(scope, receive, send_with_trace_id)
        finally:
            trace_id_var.reset(token)


class SecurityHeadersMiddleware:
    """Adds SECURITY_HEADERS (and HSTS when enabled) to every HTTP response.

    A header a route already set is kept, so a route can relax one on purpose.
    """

    def __init__(self, app: ASGIApp, *, hsts: bool = False) -> None:
        self.app = app
        self.headers = (*SECURITY_HEADERS, (HSTS_HEADER, HSTS_VALUE)) if hsts else SECURITY_HEADERS

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != HTTP_SCOPE:
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message: Message) -> None:
            if message["type"] == RESPONSE_START:
                headers = MutableHeaders(scope=message)
                for name, value in self.headers:
                    if name not in headers:
                        headers.append(name, value)
            await send(message)

        await self.app(scope, receive, send_with_headers)


def incoming_request_id(scope: Scope) -> str | None:
    """Reuse a caller's request id only when it is safe to echo back."""
    value = Headers(scope=scope).get(REQUEST_ID_HEADER)
    return value if value and _REQUEST_ID_RE.fullmatch(value) else None
