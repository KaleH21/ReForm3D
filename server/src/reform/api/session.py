import re
import secrets
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse

from reform.contracts.errors import ReformError


def problem(exc: ReformError) -> JSONResponse:
    status = {
        "NOT_FOUND": 404,
        "SESSION_REQUIRED": 403,
        "ORIGIN_REJECTED": 403,
        "VALIDATION_FAILED": 422,
        "PLANE_INVALID": 422,
        "CONSENT_REQUIRED": 422,
        "DRAFT_CONFLICT": 409,
        "PREVIEW_SUPERSEDED": 409,
        "SCALE_REQUIRED": 422,
        "JOB_NOT_CANCELLABLE": 409,
        "FORMAT_NOT_SUPPORTED": 415,
        "FILE_TOO_LARGE": 413,
        "IMAGE_TOO_MANY_PIXELS": 413,
    }.get(exc.code, 503)
    return JSONResponse(
        {
            "code": exc.code,
            "message": exc.text.message,
            "action": exc.text.action,
            "field": exc.field,
            "retryable": status == 503,
            "details": exc.details,
        },
        status_code=status,
    )


def protect(app: FastAPI, code: str) -> None:
    token = secrets.token_urlsafe(32)

    @app.exception_handler(ReformError)
    async def domain_error(request: Request, exc: ReformError) -> JSONResponse:
        return problem(exc)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        return problem(ReformError("VALIDATION_FAILED"))

    @app.get("/session", include_in_schema=False)
    async def exchange(request: Request) -> Response:
        nonlocal code
        given = request.query_params.get("code", "")
        if not code or not secrets.compare_digest(given.encode(), code.encode()):
            raise ReformError("SESSION_REQUIRED")
        code = ""
        response = RedirectResponse(
            "/",
            status_code=303,
            headers={"Referrer-Policy": "no-referrer", "Cache-Control": "no-store"},
        )
        response.set_cookie("reform", token, httponly=True, samesite="strict")
        return response

    @app.middleware("http")
    async def verify(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        host = request.headers.get("host", "")
        if not re.fullmatch(r"(127\.0\.0\.1|localhost|\[::1\])(:[0-9]{1,5})?", host):
            return problem(ReformError("ORIGIN_REJECTED"))
        if (
            request.method not in ("GET", "HEAD")
            and request.headers.get("origin") != f"http://{host}"
        ):
            return problem(ReformError("ORIGIN_REJECTED"))
        if (
            request.url.path.startswith("/api/")
            and request.url.path != "/api/v1/health"
            and not secrets.compare_digest(
                request.cookies.get("reform", "").encode(), token.encode()
            )
        ):
            return problem(ReformError("SESSION_REQUIRED"))
        return await call_next(request)
