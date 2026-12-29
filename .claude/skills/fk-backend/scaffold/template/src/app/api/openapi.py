"""The OpenAPI contract, corrected to match what the API really sends."""

from typing import Any

from fastapi import FastAPI

from app.errors.responses import document_problem_media_type


class ContractFastAPI(FastAPI):
    """FastAPI whose OpenAPI document lists errors as RFC 9457 problem details."""

    def openapi(self) -> dict[str, Any]:
        return document_problem_media_type(super().openapi())
