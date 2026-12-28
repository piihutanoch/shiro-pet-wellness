"""One error format for the whole API.

Every error response looks like:
    {"error": {"code": "email_taken", "message": "An account ...", "details": null}}

- code:    stable, machine-readable; the frontend can switch on it
- message: human-readable; safe to show to the user
- details: extra data, e.g. which form fields failed validation (or null)
"""
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class AppError(Exception):
    """Raise this from endpoints for every expected error."""

    def __init__(
        self,
        status_code: int,
        code: str,
        message: str,
        headers: dict[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code
        self.message = message
        self.headers = headers


def error_body(code: str, message: str, details: Any = None) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "details": details}}


# Codes for errors FastAPI raises by itself (404 unknown URL, 401 missing token, ...).
DEFAULT_CODES = {
    400: "bad_request",
    401: "not_authenticated",
    403: "forbidden",
    404: "not_found",
    405: "method_not_allowed",
    409: "conflict",
    422: "validation_error",
}


async def handle_app_error(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, AppError)
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(exc.code, exc.message),
        headers=exc.headers,
    )


async def handle_http_exception(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    message = exc.detail if isinstance(exc.detail, str) else "Request failed."
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(DEFAULT_CODES.get(exc.status_code, "http_error"), message),
        headers=exc.headers,  # keeps WWW-Authenticate on 401s
    )


async def handle_validation_error(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    details = []
    for err in exc.errors():
        # loc looks like ("body", "password"); drop the "body"/"query" part.
        field_path = [str(part) for part in err["loc"][1:]] or [str(err["loc"][0])]
        details.append({"field": ".".join(field_path), "message": err["msg"]})
    return JSONResponse(
        status_code=422,
        content=error_body("validation_error", "Some fields are invalid.", details),
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, handle_app_error)
    app.add_exception_handler(StarletteHTTPException, handle_http_exception)
    app.add_exception_handler(RequestValidationError, handle_validation_error)