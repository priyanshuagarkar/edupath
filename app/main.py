import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings
from app.core.exceptions import (
    AuthenticationError,
    AuthorizationError,
    CourseNotFoundError,
    EduPathError,
    FileTooLargeError,
    InvalidFileTypeError,
    LearnerNotFoundError,
    QuizNotFoundError,
    RateLimitError,
)
from app.core.logging import configure_logging, get_logger
from app.middleware.correlation_id import CorrelationIdMiddleware
from app.api.v1 import health, courses, quizzes, study_plans, graph, ask

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("edupath_startup", version=settings.app_version, environment=settings.environment)
    yield
    logger.info("edupath_shutdown")


app = FastAPI(
    title="EduPath API",
    description="Personalized AI Learning Platform — adaptive quizzes, knowledge graphs, and study plans.",
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── Middleware (outermost first) ───────────────────────────────────────────────

app.add_middleware(CorrelationIdMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    start = time.monotonic()
    response = await call_next(request)
    duration_ms = round((time.monotonic() - start) * 1000, 2)
    logger.info(
        "request_completed",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
        duration_ms=duration_ms,
    )
    return response


# ── Exception Handlers ────────────────────────────────────────────────────────

@app.exception_handler(CourseNotFoundError)
@app.exception_handler(LearnerNotFoundError)
@app.exception_handler(QuizNotFoundError)
async def not_found_handler(request: Request, exc: EduPathError):
    return JSONResponse(status_code=404, content={"success": False, "message": exc.message, "errors": []})


@app.exception_handler(AuthenticationError)
async def auth_handler(request: Request, exc: EduPathError):
    return JSONResponse(status_code=401, content={"success": False, "message": exc.message, "errors": []})


@app.exception_handler(AuthorizationError)
async def forbidden_handler(request: Request, exc: EduPathError):
    return JSONResponse(status_code=403, content={"success": False, "message": exc.message, "errors": []})


@app.exception_handler(InvalidFileTypeError)
@app.exception_handler(FileTooLargeError)
async def bad_request_handler(request: Request, exc: EduPathError):
    return JSONResponse(status_code=400, content={"success": False, "message": exc.message, "errors": []})


@app.exception_handler(RateLimitError)
async def rate_limit_handler(request: Request, exc: EduPathError):
    return JSONResponse(status_code=429, content={"success": False, "message": exc.message, "errors": []})


@app.exception_handler(EduPathError)
async def generic_domain_handler(request: Request, exc: EduPathError):
    logger.error("unhandled_domain_error", error=exc.message, details=exc.details)
    return JSONResponse(status_code=500, content={"success": False, "message": "An internal error occurred.", "errors": []})


@app.exception_handler(Exception)
async def unhandled_handler(request: Request, exc: Exception):
    logger.exception("unhandled_exception", error=str(exc))
    return JSONResponse(status_code=500, content={"success": False, "message": "An unexpected error occurred.", "errors": []})


# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(health.router)
app.include_router(courses.router, prefix="/api/v1")
app.include_router(quizzes.router, prefix="/api/v1")
app.include_router(study_plans.router, prefix="/api/v1")
app.include_router(graph.router, prefix="/api/v1")
app.include_router(ask.router, prefix="/api/v1")
