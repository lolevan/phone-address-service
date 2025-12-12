from __future__ import annotations

import uuid
from contextlib import asynccontextmanager
from typing import Any, Callable

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import ORJSONResponse

from app.api.v1.router import router as v1_router
from app.core.config import get_settings
from app.core.errors import ConflictError, NotFoundError
from app.core.logging import configure_logging, get_logger
from app.db.redis import close_redis_client, create_redis_client
from app.schemas.errors import (
    ConflictErrorSchema,
    NotFoundErrorSchema,
    ServerErrorSchema,
    ValidationErrorSchema,
)

logger = get_logger(__name__)


def _request_id_middleware() -> Callable:
    async def middleware(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    return middleware


def _err(
    *,
    status_code: int,
    request: Request,
    code: str,
    message: str,
    details: Any | None = None,
):
    return ORJSONResponse(
        status_code=status_code,
        content={
            "error": {"code": code, "message": message, "details": details},
            "request_id": getattr(request.state, "request_id", None),
        },
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    app.state.settings = settings

    app.state.redis = await create_redis_client(settings.redis_url)
    logger.info("redis_connected", extra={"redis_url": settings.redis_url})

    try:
        yield
    finally:
        await close_redis_client(app.state.redis)
        logger.info("redis_disconnected")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.version,
        default_response_class=ORJSONResponse,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    app.middleware("http")(_request_id_middleware())

    @app.get("/health", tags=["health"])
    async def health():
        return {"status": "ok"}

    app.include_router(v1_router, prefix=settings.api_prefix)

    # --- Domain errors -> HTTP ---
    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError):
        return _err(
            status_code=404,
            request=request,
            code="not_found",
            message=exc.message,
            details=exc.details,
        )

    @app.exception_handler(ConflictError)
    async def conflict_handler(request: Request, exc: ConflictError):
        return _err(
            status_code=409,
            request=request,
            code="conflict",
            message=exc.message,
            details=exc.details,
        )

    # --- Validation errors (FastAPI/Pydantic) -> HTTP 422 ---
    @app.exception_handler(RequestValidationError)
    async def request_validation_handler(request: Request, exc: RequestValidationError):
        # exc.errors(): list[dict] - already JSON serializable
        return _err(
            status_code=422,
            request=request,
            code="validation_error",
            message="Request validation failed",
            details={"errors": exc.errors()},
        )

    # --- Last resort: hide internals, return stable 500 schema ---
    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("unhandled_exception", extra={"request_id": getattr(request.state, "request_id", None)})
        return _err(
            status_code=500,
            request=request,
            code="server_error",
            message="Internal server error",
            details=None,
        )

    return app


app = create_app()
