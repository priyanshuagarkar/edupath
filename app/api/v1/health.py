import boto3
from fastapi import APIRouter
from botocore.exceptions import BotoCoreError, ClientError
from app.core.config import settings
from app.core.logging import get_logger

router = APIRouter(tags=["health"])
logger = get_logger(__name__)


@router.get("/health")
async def health():
    return {
        "status": "healthy",
        "version": settings.app_version,
        "environment": settings.environment,
    }


@router.get("/ready")
async def ready():
    checks: dict[str, str] = {}
    healthy = True

    try:
        dynamodb = boto3.client("dynamodb", **settings.boto3_kwargs)
        dynamodb.describe_table(TableName=settings.dynamodb_courses_table)
        checks["dynamodb"] = "ok"
    except (BotoCoreError, ClientError) as exc:
        checks["dynamodb"] = f"error: {exc}"
        healthy = False

    try:
        s3 = boto3.client("s3", **settings.boto3_kwargs)
        s3.head_bucket(Bucket=settings.s3_pdfs_bucket)
        checks["s3"] = "ok"
    except (BotoCoreError, ClientError) as exc:
        checks["s3"] = f"error: {exc}"
        healthy = False

    status_code = 200 if healthy else 503
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=status_code,
        content={"status": "ready" if healthy else "degraded", "checks": checks},
    )


@router.get("/live")
async def live():
    return {"status": "alive"}
