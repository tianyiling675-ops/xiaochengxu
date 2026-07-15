from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fastapi import Request
    from fastapi.responses import JSONResponse


class ApiError(Exception):
    def __init__(self, code: str, message: str, details: object | None = None, status_code: int = 400):
        self.code = code
        self.message = message
        self.details = details
        self.status_code = status_code


async def api_error_handler(_: "Request", exc: ApiError) -> "JSONResponse":
    from fastapi.responses import JSONResponse

    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code, "message": exc.message, "details": exc.details}},
    )
