import re
import string
from http import HTTPStatus
from types import MappingProxyType

import pytest

from app.core.i18n import Language
from app.errors.base import AppError, NotFoundError
from app.errors.common import InvalidRequestError, UnexpectedHttpError
from app.errors.responses import document_problem_media_type, error_responses
from app.errors.validation import (
    FALLBACK_RULE,
    FieldRule,
    field_rules,
    register_field_rule,
    reject_null,
    to_field_errors,
)

CODE_FORMAT = re.compile(r"^[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$")


def placeholders(template: str) -> set[str]:
    return {name for _, name, _, _ in string.Formatter().parse(template) if name}


class TestErrorCatalog:
    def test_should_define_every_language_when_error_is_registered(self, subtests) -> None:
        for code, error in AppError.registry().items():
            with subtests.test(code=code):
                assert set(error.messages) == set(Language)
                assert CODE_FORMAT.match(code)

    def test_should_use_same_placeholders_when_translating(self, subtests) -> None:
        for code, error in AppError.registry().items():
            with subtests.test(code=code):
                sets = [placeholders(text) for text in error.messages.values()]
                assert all(found == sets[0] for found in sets)

    def test_should_translate_every_field_rule_when_rule_exists(self, subtests) -> None:
        for error_type, rule in {**field_rules(), "fallback": FALLBACK_RULE}.items():
            with subtests.test(error_type=error_type):
                assert set(rule.messages) == set(Language)
                assert CODE_FORMAT.match(rule.code)

    def test_should_keep_field_codes_apart_when_compared_with_error_codes(self) -> None:
        field_codes = {rule.code for rule in field_rules().values()}
        assert field_codes.isdisjoint(AppError.registry())


class TestAppErrorDefinition:
    def test_should_reject_subclass_when_code_is_missing(self) -> None:
        with pytest.raises(TypeError):
            type("BrokenError", (NotFoundError,), {"messages": {Language.EN: "x"}})

    def test_should_reject_subclass_when_code_is_already_used(self) -> None:
        existing = next(iter(AppError.registry()))
        with pytest.raises(TypeError):
            type("CopyError", (NotFoundError,), {"code": existing, "messages": {Language.EN: "x"}})

    def test_should_fall_back_to_english_when_language_is_missing(self) -> None:
        class OnlyEnglishError(NotFoundError):
            code = "TEST_ONLY_ENGLISH"
            messages = MappingProxyType({Language.EN: "Thing {name} is missing."})

        assert OnlyEnglishError(name="a").render(Language.VI) == "Thing a is missing."

    def test_should_keep_framework_status_when_http_error_is_unexpected(self) -> None:
        error = UnexpectedHttpError(HTTPStatus.IM_A_TEAPOT)
        assert error.status_code is HTTPStatus.IM_A_TEAPOT
        assert error.details == ()


class TestFieldErrors:
    def test_should_fill_context_when_rule_has_placeholders(self) -> None:
        errors = [{"type": "string_too_long", "loc": ("body", "name"), "ctx": {"max_length": 5}}]
        [detail] = to_field_errors(errors, Language.VI)
        assert (detail.field, detail.code) == ("body.name", "TEXT_TOO_LONG")
        assert "5" in detail.message

    def test_should_use_fallback_when_error_type_is_unknown(self) -> None:
        [detail] = to_field_errors([{"type": "brand_new", "loc": ("query", "q")}], Language.EN)
        assert detail.code == FALLBACK_RULE.code

    def test_should_keep_placeholder_when_context_value_is_missing(self) -> None:
        [detail] = to_field_errors([{"type": "string_too_short", "loc": ()}], Language.EN)
        assert "{min_length}" in detail.message

    def test_should_reject_registration_when_type_is_taken_by_another_rule(self) -> None:
        rule = FieldRule(code="OTHER", messages={Language.EN: "x", Language.VI: "x"})
        with pytest.raises(ValueError, match="already registered"):
            register_field_rule("missing", rule)

    def test_should_accept_registration_when_same_rule_is_registered_again(self) -> None:
        register_field_rule("missing", field_rules()["missing"])

    def test_should_raise_when_value_is_null(self) -> None:
        with pytest.raises(ValueError, match="null"):
            reject_null(None)

    def test_should_return_value_when_value_is_not_null(self) -> None:
        assert reject_null("ok") == "ok"

    def test_should_carry_details_when_request_is_invalid(self) -> None:
        details = to_field_errors([{"type": "missing", "loc": ("body", "x")}], Language.EN)
        error = InvalidRequestError(details)
        assert list(error.details) == details
        assert "1" in error.render(Language.EN)


class TestErrorResponses:
    def test_should_group_codes_by_status_when_documenting_a_route(self) -> None:
        responses = error_responses(UnexpectedHttpError)
        assert set(responses) == {400, 422, 500, 503}
        assert responses[400]["description"] == "HTTP_ERROR"

    def test_should_leave_other_models_alone_when_documenting_the_media_type(self) -> None:
        content = {"application/json": {"schema": {"$ref": "#/components/schemas/Other"}}}
        schema = {"paths": {"/x": {"get": {"responses": {"200": {"content": content}, "204": {}}}}}}
        document_problem_media_type(schema)
        assert set(content) == {"application/json"}
