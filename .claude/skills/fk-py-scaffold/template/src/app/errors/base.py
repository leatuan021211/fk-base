"""Error hierarchy. Every distinct failure is its own subclass with a unique code and
its own message in every supported language."""

from collections.abc import Mapping, Sequence
from http import HTTPStatus
from types import MappingProxyType
from typing import Any, ClassVar

from app.core.i18n import FALLBACK_LANGUAGE, Language
from app.errors.schemas import FieldErrorDetail

type Messages = Mapping[Language, str]

_REQUIRED_OWN_ATTRIBUTES = ("code", "messages")


def translations(*, en: str, vi: str) -> Messages:
    """Messages for every supported language. Adding a Language adds a required argument."""
    return MappingProxyType({Language.EN: en, Language.VI: vi})


class AppError(Exception):
    """Base of every error the API returns.

    Concrete subclasses define ``code`` (unique, UPPER_SNAKE), ``status`` (usually
    inherited from a category below) and ``messages`` ({Language: template}). Template
    placeholders are filled from the keyword arguments given at the raise site.
    """

    code: ClassVar[str]
    status: ClassVar[HTTPStatus]
    messages: ClassVar[Messages]
    _registry: ClassVar[dict[str, type["AppError"]]] = {}

    def __init_subclass__(cls, *, abstract: bool = False, **kwargs: Any) -> None:  # noqa: ANN401
        super().__init_subclass__(**kwargs)
        if abstract:
            return
        missing = [name for name in _REQUIRED_OWN_ATTRIBUTES if name not in cls.__dict__]
        if missing or not hasattr(cls, "status"):
            message = f"{cls.__qualname__} must define code, messages and status"
            raise TypeError(message)
        existing = AppError._registry.get(cls.code)
        if existing is not None and _identity(existing) != _identity(cls):
            message = f"error code {cls.code} is used by {_identity(existing)} and {_identity(cls)}"
            raise TypeError(message)
        AppError._registry[cls.code] = cls

    def __init__(self, **params: object) -> None:
        self.params: dict[str, object] = params
        super().__init__(self.render(FALLBACK_LANGUAGE))

    @property
    def status_code(self) -> HTTPStatus:
        return self.status

    @property
    def details(self) -> Sequence[FieldErrorDetail]:
        return ()

    def render(self, language: Language) -> str:
        template = self.messages.get(language) or self.messages[FALLBACK_LANGUAGE]
        return template.format_map(self.params)

    @classmethod
    def registry(cls) -> Mapping[str, type["AppError"]]:
        return MappingProxyType(AppError._registry)


def _identity(cls: type) -> str:
    return f"{cls.__module__}.{cls.__qualname__}"


class BadRequestError(AppError, abstract=True):
    status = HTTPStatus.BAD_REQUEST


class AuthenticationError(AppError, abstract=True):
    status = HTTPStatus.UNAUTHORIZED


class PermissionDeniedError(AppError, abstract=True):
    status = HTTPStatus.FORBIDDEN


class NotFoundError(AppError, abstract=True):
    status = HTTPStatus.NOT_FOUND


class ConflictError(AppError, abstract=True):
    status = HTTPStatus.CONFLICT


class BusinessRuleError(AppError, abstract=True):
    status = HTTPStatus.UNPROCESSABLE_ENTITY


class ServiceUnavailableError(AppError, abstract=True):
    status = HTTPStatus.SERVICE_UNAVAILABLE


class InternalError(AppError, abstract=True):
    status = HTTPStatus.INTERNAL_SERVER_ERROR
