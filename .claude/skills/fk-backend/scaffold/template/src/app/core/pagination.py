"""Framework-free pagination values passed between router, service and repository."""

from collections.abc import Sequence
from dataclasses import dataclass

from app.core.constants import FIRST_PAGE


@dataclass(frozen=True, slots=True)
class PageRequest:
    page: int
    size: int

    @property
    def offset(self) -> int:
        return (self.page - FIRST_PAGE) * self.size


@dataclass(frozen=True, slots=True)
class PageResult[ItemT]:
    items: Sequence[ItemT]
    total: int
    request: PageRequest
