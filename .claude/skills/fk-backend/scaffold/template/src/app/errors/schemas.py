"""Response body for every error: RFC 9457 problem details plus a stable ``code``."""

from pydantic import BaseModel, Field


class FieldErrorDetail(BaseModel):
    field: str = Field(description="Location of the invalid value, e.g. body.name")
    code: str = Field(description="Stable machine-readable code for this field error")
    message: str = Field(description="Human-readable message in the negotiated language")


class ProblemDetail(BaseModel):
    type: str = Field(description="URI identifying the error type")
    title: str = Field(description="HTTP status phrase")
    status: int
    detail: str = Field(description="Message in the negotiated language")
    code: str = Field(description="Stable machine-readable error code")
    instance: str = Field(description="Request path")
    trace_id: str = Field(description="Correlates the response with server logs")
    errors: list[FieldErrorDetail] | None = None
