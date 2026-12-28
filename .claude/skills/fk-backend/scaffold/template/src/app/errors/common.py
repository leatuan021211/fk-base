"""Errors shared by every feature: protocol, validation, database and server failures."""

from collections.abc import Sequence
from http import HTTPStatus

from app.errors.base import (
    AuthenticationError,
    BadRequestError,
    BusinessRuleError,
    ConflictError,
    InternalError,
    NotFoundError,
    PermissionDeniedError,
    ServiceUnavailableError,
    translations,
)
from app.errors.schemas import FieldErrorDetail


class RouteNotFoundError(NotFoundError):
    code = "ROUTE_NOT_FOUND"
    messages = translations(
        en="The path {path} does not exist.",
        vi="Đường dẫn {path} không tồn tại.",
    )


class MethodNotAllowedError(BadRequestError):
    code = "METHOD_NOT_ALLOWED"
    status = HTTPStatus.METHOD_NOT_ALLOWED
    messages = translations(
        en="The method {method} is not allowed on {path}.",
        vi="Phương thức {method} không được hỗ trợ tại {path}.",
    )


class MalformedBodyError(BadRequestError):
    code = "MALFORMED_BODY"
    messages = translations(
        en="The request body is not valid JSON.",
        vi="Nội dung yêu cầu không phải JSON hợp lệ.",
    )


class InvalidRequestError(BusinessRuleError):
    code = "INVALID_REQUEST"
    messages = translations(
        en="The request has {count} invalid value(s).",
        vi="Yêu cầu có {count} giá trị không hợp lệ.",
    )

    def __init__(self, details: Sequence[FieldErrorDetail]) -> None:
        self._details = tuple(details)
        super().__init__(count=len(self._details))

    @property
    def details(self) -> Sequence[FieldErrorDetail]:
        return self._details


class AuthenticationRequiredError(AuthenticationError):
    code = "AUTHENTICATION_REQUIRED"
    messages = translations(
        en="Sign in to continue.",
        vi="Vui lòng đăng nhập để tiếp tục.",
    )


class AccessDeniedError(PermissionDeniedError):
    code = "ACCESS_DENIED"
    messages = translations(
        en="You do not have permission for this action.",
        vi="Bạn không có quyền thực hiện thao tác này.",
    )


class UnexpectedHttpError(BadRequestError):
    """Any other protocol-level status raised by the framework."""

    code = "HTTP_ERROR"
    messages = translations(
        en="The request could not be processed: {reason}.",
        vi="Không thể xử lý yêu cầu: {reason}.",
    )

    def __init__(self, status: HTTPStatus) -> None:
        self._status = status
        super().__init__(reason=status.phrase)

    @property
    def status_code(self) -> HTTPStatus:
        return self._status


class DuplicateValueError(ConflictError):
    code = "DUPLICATE_VALUE"
    messages = translations(
        en="A record with the same unique value already exists.",
        vi="Đã tồn tại bản ghi có cùng giá trị duy nhất.",
    )


class ReferenceNotFoundError(ConflictError):
    code = "REFERENCE_NOT_FOUND"
    messages = translations(
        en="A referenced record does not exist.",
        vi="Bản ghi được tham chiếu không tồn tại.",
    )


class ResourceInUseError(ConflictError):
    code = "RESOURCE_IN_USE"
    messages = translations(
        en="The record is still used by other records.",
        vi="Bản ghi vẫn đang được bản ghi khác sử dụng.",
    )


class ConcurrentUpdateError(ConflictError):
    code = "CONCURRENT_UPDATE"
    messages = translations(
        en="The record was changed by another request. Retry the operation.",
        vi="Bản ghi vừa được yêu cầu khác thay đổi. Hãy thử lại.",
    )


class RequiredValueMissingError(BusinessRuleError):
    code = "REQUIRED_VALUE_MISSING"
    messages = translations(
        en="A required value is missing.",
        vi="Thiếu giá trị bắt buộc.",
    )


class ConstraintViolationError(BusinessRuleError):
    code = "CONSTRAINT_VIOLATION"
    messages = translations(
        en="A value breaks a data rule.",
        vi="Một giá trị vi phạm quy tắc dữ liệu.",
    )


class ValueTooLongError(BusinessRuleError):
    code = "VALUE_TOO_LONG"
    messages = translations(
        en="A value is longer than the storage allows.",
        vi="Một giá trị dài hơn mức cho phép khi lưu trữ.",
    )


class TextNotStorableError(BusinessRuleError):
    """PostgreSQL text cannot hold NUL (U+0000), which is valid inside a JSON string."""

    code = "TEXT_NOT_STORABLE"
    messages = translations(
        en="A text value contains a character that cannot be stored.",
        vi="Một giá trị văn bản chứa ký tự không thể lưu trữ.",
    )


class ValueOutOfRangeError(BusinessRuleError):
    code = "VALUE_OUT_OF_RANGE"
    messages = translations(
        en="A number is outside the range the storage allows.",
        vi="Một số nằm ngoài khoảng cho phép khi lưu trữ.",
    )


class DatabaseUnavailableError(ServiceUnavailableError):
    code = "DATABASE_UNAVAILABLE"
    messages = translations(
        en="The database is unavailable. Try again shortly.",
        vi="Cơ sở dữ liệu tạm thời không khả dụng. Hãy thử lại sau ít phút.",
    )


class DatabaseBusyError(ServiceUnavailableError):
    code = "DATABASE_BUSY"
    messages = translations(
        en="The database is busy. Try again shortly.",
        vi="Cơ sở dữ liệu đang quá tải. Hãy thử lại sau ít phút.",
    )


class DatabaseTimeoutError(ServiceUnavailableError):
    code = "DATABASE_TIMEOUT"
    status = HTTPStatus.GATEWAY_TIMEOUT
    messages = translations(
        en="The database took too long to answer.",
        vi="Cơ sở dữ liệu phản hồi quá lâu.",
    )


class DatabaseError(InternalError):
    code = "DATABASE_ERROR"
    messages = translations(
        en="The database rejected the operation. Quote the trace ID when reporting it.",
        vi="Cơ sở dữ liệu từ chối thao tác. Hãy gửi kèm mã trace khi báo lỗi.",
    )


class InternalServerError(InternalError):
    code = "INTERNAL_ERROR"
    messages = translations(
        en="An unexpected error occurred. Quote the trace ID when reporting it.",
        vi="Đã xảy ra lỗi không mong muốn. Hãy gửi kèm mã trace khi báo lỗi.",
    )
