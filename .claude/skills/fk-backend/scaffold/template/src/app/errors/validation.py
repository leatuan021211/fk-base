"""Field-level validation errors: one code and one message per Pydantic error type.

Custom validators raise ``PydanticCustomError(<type>, ...)`` and register a rule for
``<type>`` with :func:`register_field_rule`, so their messages are translated too.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any, Final

from pydantic_core import PydanticCustomError

from app.core.i18n import FALLBACK_LANGUAGE, Language
from app.errors.base import Messages, translations
from app.errors.schemas import FieldErrorDetail

LOCATION_SEPARATOR: Final = "."
JSON_INVALID_TYPE: Final = "json_invalid"
NOT_NULLABLE_TYPE: Final = "not_nullable"
NOT_NULLABLE_FALLBACK: Final = "Value must not be null"


@dataclass(frozen=True, slots=True)
class FieldRule:
    code: str
    messages: Messages

    def render(self, language: Language, context: Mapping[str, Any]) -> str:
        template = self.messages.get(language) or self.messages[FALLBACK_LANGUAGE]
        return template.format_map(_KeepMissing(context))


class _KeepMissing(dict[str, Any]):
    def __missing__(self, key: str) -> str:
        return "{" + key + "}"


def _rule(code: str, en: str, vi: str) -> FieldRule:
    return FieldRule(code=code, messages=translations(en=en, vi=vi))


FALLBACK_RULE: Final = _rule("FIELD_INVALID", "This value is not valid.", "Giá trị không hợp lệ.")

_RULES: dict[str, FieldRule] = {
    "missing": _rule("FIELD_REQUIRED", "This field is required.", "Trường này là bắt buộc."),
    "extra_forbidden": _rule(
        "FIELD_UNKNOWN", "This field is not allowed.", "Trường này không được phép."
    ),
    NOT_NULLABLE_TYPE: _rule(
        "FIELD_NOT_NULLABLE", "This field cannot be null.", "Trường này không được để trống (null)."
    ),
    "string_type": _rule("NOT_A_STRING", "Must be text.", "Phải là chuỗi ký tự."),
    "string_too_short": _rule(
        "TEXT_TOO_SHORT",
        "Must have at least {min_length} character(s).",
        "Phải có ít nhất {min_length} ký tự.",
    ),
    "string_too_long": _rule(
        "TEXT_TOO_LONG",
        "Must have at most {max_length} character(s).",
        "Chỉ được tối đa {max_length} ký tự.",
    ),
    "string_pattern_mismatch": _rule(
        "TEXT_PATTERN_MISMATCH", "Must match the pattern {pattern}.", "Phải khớp mẫu {pattern}."
    ),
    "int_type": _rule("NOT_AN_INTEGER", "Must be a whole number.", "Phải là số nguyên."),
    "int_parsing": _rule("NOT_AN_INTEGER", "Must be a whole number.", "Phải là số nguyên."),
    "int_from_float": _rule("NOT_AN_INTEGER", "Must be a whole number.", "Phải là số nguyên."),
    "float_type": _rule("NOT_A_NUMBER", "Must be a number.", "Phải là số."),
    "float_parsing": _rule("NOT_A_NUMBER", "Must be a number.", "Phải là số."),
    "decimal_type": _rule("NOT_A_DECIMAL", "Must be a decimal number.", "Phải là số thập phân."),
    "decimal_parsing": _rule("NOT_A_DECIMAL", "Must be a decimal number.", "Phải là số thập phân."),
    "decimal_max_digits": _rule(
        "DECIMAL_TOO_MANY_DIGITS",
        "Must have at most {max_digits} digits.",
        "Chỉ được tối đa {max_digits} chữ số.",
    ),
    "decimal_max_places": _rule(
        "DECIMAL_TOO_MANY_PLACES",
        "Must have at most {decimal_places} decimal places.",
        "Chỉ được tối đa {decimal_places} chữ số thập phân.",
    ),
    "greater_than": _rule("NUMBER_TOO_SMALL", "Must be greater than {gt}.", "Phải lớn hơn {gt}."),
    "greater_than_equal": _rule(
        "NUMBER_BELOW_MINIMUM", "Must be at least {ge}.", "Phải lớn hơn hoặc bằng {ge}."
    ),
    "less_than": _rule("NUMBER_TOO_LARGE", "Must be less than {lt}.", "Phải nhỏ hơn {lt}."),
    "less_than_equal": _rule(
        "NUMBER_ABOVE_MAXIMUM", "Must be at most {le}.", "Phải nhỏ hơn hoặc bằng {le}."
    ),
    "multiple_of": _rule(
        "NUMBER_NOT_MULTIPLE",
        "Must be a multiple of {multiple_of}.",
        "Phải là bội số của {multiple_of}.",
    ),
    "bool_type": _rule("NOT_A_BOOLEAN", "Must be true or false.", "Phải là true hoặc false."),
    "bool_parsing": _rule("NOT_A_BOOLEAN", "Must be true or false.", "Phải là true hoặc false."),
    "uuid_type": _rule("NOT_A_UUID", "Must be a valid UUID.", "Phải là UUID hợp lệ."),
    "uuid_parsing": _rule("NOT_A_UUID", "Must be a valid UUID.", "Phải là UUID hợp lệ."),
    "date_parsing": _rule(
        "NOT_A_DATE", "Must be a date (YYYY-MM-DD).", "Phải là ngày (YYYY-MM-DD)."
    ),
    "date_type": _rule("NOT_A_DATE", "Must be a date (YYYY-MM-DD).", "Phải là ngày (YYYY-MM-DD)."),
    "datetime_parsing": _rule(
        "NOT_A_DATETIME", "Must be a date and time (ISO 8601).", "Phải là ngày giờ (ISO 8601)."
    ),
    "datetime_type": _rule(
        "NOT_A_DATETIME", "Must be a date and time (ISO 8601).", "Phải là ngày giờ (ISO 8601)."
    ),
    "enum": _rule(
        "INVALID_CHOICE", "Must be one of: {expected}.", "Phải là một trong: {expected}."
    ),
    "literal_error": _rule(
        "INVALID_CHOICE", "Must be one of: {expected}.", "Phải là một trong: {expected}."
    ),
    "list_type": _rule("NOT_A_LIST", "Must be a list.", "Phải là danh sách."),
    "too_short": _rule(
        "LIST_TOO_SHORT",
        "Must have at least {min_length} item(s).",
        "Phải có ít nhất {min_length} phần tử.",
    ),
    "too_long": _rule(
        "LIST_TOO_LONG",
        "Must have at most {max_length} item(s).",
        "Chỉ được tối đa {max_length} phần tử.",
    ),
    "dict_type": _rule("NOT_AN_OBJECT", "Must be an object.", "Phải là đối tượng."),
    "model_type": _rule("NOT_AN_OBJECT", "Must be an object.", "Phải là đối tượng."),
    "model_attributes_type": _rule("NOT_AN_OBJECT", "Must be an object.", "Phải là đối tượng."),
    "url_parsing": _rule("NOT_A_URL", "Must be a valid URL.", "Phải là URL hợp lệ."),
    "url_type": _rule("NOT_A_URL", "Must be a valid URL.", "Phải là URL hợp lệ."),
    "value_error": _rule("INVALID_VALUE", "This value is not valid.", "Giá trị không hợp lệ."),
}


def register_field_rule(error_type: str, rule: FieldRule) -> None:
    """Register the message for a custom ``PydanticCustomError`` type."""
    existing = _RULES.get(error_type)
    if existing is not None and existing != rule:
        message = f"field error type {error_type} is already registered"
        raise ValueError(message)
    _RULES[error_type] = rule


def field_rules() -> Mapping[str, FieldRule]:
    return dict(_RULES)


def rule_for(error_type: str) -> FieldRule:
    return _RULES.get(error_type, FALLBACK_RULE)


def to_field_errors(
    errors: Iterable[Mapping[str, Any]], language: Language
) -> list[FieldErrorDetail]:
    """Convert Pydantic error dicts into translated field errors."""
    details = []
    for error in errors:
        rule = rule_for(str(error.get("type")))
        location = LOCATION_SEPARATOR.join(str(part) for part in error.get("loc", ()))
        context = error.get("ctx") or {}
        details.append(
            FieldErrorDetail(field=location, code=rule.code, message=rule.render(language, context))
        )
    return details


def reject_null[T](value: T | None) -> T:
    """Use in ``field_validator(mode="before")`` for optional-but-not-nullable fields."""
    if value is None:
        raise PydanticCustomError(NOT_NULLABLE_TYPE, NOT_NULLABLE_FALLBACK)
    return value
