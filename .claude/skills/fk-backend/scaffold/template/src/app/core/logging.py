"""Logging setup. One place, called by the app factory.

Every line carries the request's trace id (set by RequestContextMiddleware), so a log
line can be matched to the X-Request-ID the caller saw. Production writes JSON lines.
"""

import json
import logging
from contextvars import ContextVar
from typing import Final

from app.core.constants import LOG_FORMAT, NO_TRACE_ID, TRACE_ID_STATE_KEY

trace_id_var: Final[ContextVar[str]] = ContextVar(TRACE_ID_STATE_KEY, default=NO_TRACE_ID)


class TraceIdFilter(logging.Filter):
    """Copies the current trace id onto each record as ``record.trace_id``."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.trace_id = trace_id_var.get()
        return True


class JsonFormatter(logging.Formatter):
    """One JSON object per line, for log collectors."""

    def format(self, record: logging.LogRecord) -> str:
        entry: dict[str, object] = {
            "time": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            TRACE_ID_STATE_KEY: getattr(record, TRACE_ID_STATE_KEY, NO_TRACE_ID),
        }
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, ensure_ascii=False)


def configure_logging(level: str, *, json_lines: bool = False) -> None:
    handler = logging.StreamHandler()
    handler.addFilter(TraceIdFilter())
    handler.setFormatter(JsonFormatter() if json_lines else logging.Formatter(LOG_FORMAT))
    logging.basicConfig(level=level.upper(), handlers=[handler], force=True)
