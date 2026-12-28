"""HTTP side of pagination: query parameters in, ``Page`` envelope out."""

import math
from typing import Annotated

from fastapi import Depends, Query
from pydantic import BaseModel

from app.core.constants import (
    DEFAULT_PAGE_SIZE,
    FIRST_PAGE,
    MAX_PAGE,
    MAX_PAGE_SIZE,
    MIN_PAGE_SIZE,
)
from app.core.pagination import PageRequest


def page_request(
    page: Annotated[
        int, Query(ge=FIRST_PAGE, le=MAX_PAGE, description="1-based page number")
    ] = FIRST_PAGE,
    size: Annotated[
        int, Query(ge=MIN_PAGE_SIZE, le=MAX_PAGE_SIZE, description="Items per page")
    ] = DEFAULT_PAGE_SIZE,
) -> PageRequest:
    return PageRequest(page=page, size=size)


PageRequestDep = Annotated[PageRequest, Depends(page_request)]


class Page[ItemT](BaseModel):
    items: list[ItemT]
    total: int
    page: int
    size: int
    pages: int

    @classmethod
    def of(cls, items: list[ItemT], total: int, request: PageRequest) -> "Page[ItemT]":
        return cls(
            items=items,
            total=total,
            page=request.page,
            size=request.size,
            pages=math.ceil(total / request.size),
        )
