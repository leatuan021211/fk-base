"""Supported languages and Accept-Language negotiation."""

from collections.abc import Iterable
from enum import StrEnum
from typing import Final


class Language(StrEnum):
    EN = "en"
    VI = "vi"


FALLBACK_LANGUAGE: Final = Language.EN
SUPPORTED_LANGUAGES: Final = frozenset(language.value for language in Language)

_LANGUAGE_SEPARATOR: Final = ","
_PARAM_SEPARATOR: Final = ";"
_QUALITY_PREFIX: Final = "q="
_SUBTAG_SEPARATOR: Final = "-"
_DEFAULT_QUALITY: Final = 1.0
_REJECTED_QUALITY: Final = 0.0


def negotiate_language(header: str | None, default: Language) -> Language:
    """Pick the best supported language from an Accept-Language header."""
    if not header:
        return default
    ranked: list[tuple[float, int, str]] = []
    for position, part in enumerate(header.split(_LANGUAGE_SEPARATOR)):
        tag, *params = (piece.strip() for piece in part.split(_PARAM_SEPARATOR))
        quality = _quality(params)
        if quality > _REJECTED_QUALITY:
            ranked.append((-quality, position, tag.lower()))
    for _, _, tag in sorted(ranked):
        primary = tag.split(_SUBTAG_SEPARATOR)[0]
        if primary in SUPPORTED_LANGUAGES:
            return Language(primary)
    return default


def _quality(params: Iterable[str]) -> float:
    for param in params:
        if param.startswith(_QUALITY_PREFIX):
            try:
                return float(param.removeprefix(_QUALITY_PREFIX))
            except ValueError:
                return _REJECTED_QUALITY
    return _DEFAULT_QUALITY
