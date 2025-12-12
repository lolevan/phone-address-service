from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class ErrorInfoBase(BaseModel):
    code: str = Field(..., description="Stable machine-readable error code.")
    message: str = Field(..., description="Human-readable error message.")
    details: Any | None = Field(
        default=None,
        description="Optional structured details for debugging/clients.",
    )


class ErrorResponseBase(BaseModel):
    error: ErrorInfoBase
    request_id: str | None = Field(
        default=None,
        description="Correlation id for tracing the request end-to-end.",
        examples=["c6c0fd9c-9b2e-44de-8c12-0d62af0b65f2"],
    )


class NotFoundErrorInfo(ErrorInfoBase):
    code: Literal["not_found"] = "not_found"


class ConflictErrorInfo(ErrorInfoBase):
    code: Literal["conflict"] = "conflict"


class ValidationErrorInfo(ErrorInfoBase):
    code: Literal["validation_error"] = "validation_error"


class UnauthorizedErrorInfo(ErrorInfoBase):
    code: Literal["unauthorized"] = "unauthorized"


class ServerErrorInfo(ErrorInfoBase):
    code: Literal["server_error"] = "server_error"


class NotFoundErrorSchema(ErrorResponseBase):
    error: NotFoundErrorInfo


class ConflictErrorSchema(ErrorResponseBase):
    error: ConflictErrorInfo


class ValidationErrorSchema(ErrorResponseBase):
    error: ValidationErrorInfo


class UnauthorizedErrorSchema(ErrorResponseBase):
    error: UnauthorizedErrorInfo


class ServerErrorSchema(ErrorResponseBase):
    error: ServerErrorInfo
