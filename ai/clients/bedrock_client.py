"""
Thin boto3 wrapper around Amazon Bedrock Converse API.

Retries up to 3 times for throttling / transient errors.
Logs model, latency, and token usage on every call.
"""

import json
import time
from typing import Any

import boto3
from botocore.exceptions import ClientError

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

_client: Any = None
_MAX_RETRIES = 3
_BACKOFF_BASE = 1.5  # seconds


def _get_client() -> Any:
    global _client
    if _client is None:
        _client = boto3.client("bedrock-runtime", region_name=settings.bedrock_region)
    return _client


def invoke(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.3,
    max_tokens: int = 1024,
    model_id: str | None = None,
) -> str:
    """
    Call Claude via Bedrock Converse API.

    Returns the text content of the first message block.
    Raises RuntimeError after all retries are exhausted.
    """
    model = model_id or settings.bedrock_model_id
    client = _get_client()

    messages = [{"role": "user", "content": [{"text": user_prompt}]}]
    system = [{"text": system_prompt}] if system_prompt else []

    last_error: Exception | None = None
    for attempt in range(1, _MAX_RETRIES + 1):
        start = time.monotonic()
        try:
            response = client.converse(
                modelId=model,
                messages=messages,
                system=system,
                inferenceConfig={
                    "temperature": temperature,
                    "maxTokens": max_tokens,
                },
            )
            latency_ms = round((time.monotonic() - start) * 1000, 2)

            usage = response.get("usage", {})
            logger.info(
                "bedrock_invoked",
                model=model,
                latency_ms=latency_ms,
                input_tokens=usage.get("inputTokens"),
                output_tokens=usage.get("outputTokens"),
                attempt=attempt,
            )

            content = response["output"]["message"]["content"]
            return "".join(block.get("text", "") for block in content)

        except ClientError as exc:
            code = exc.response["Error"]["Code"]
            if code in ("ThrottlingException", "ServiceUnavailableException", "ModelTimeoutException"):
                wait = _BACKOFF_BASE ** attempt
                logger.warning("bedrock_throttled", attempt=attempt, wait_s=wait, code=code)
                time.sleep(wait)
                last_error = exc
            else:
                logger.error("bedrock_client_error", code=code, error=str(exc))
                raise

    raise RuntimeError(f"Bedrock call failed after {_MAX_RETRIES} retries: {last_error}")


def invoke_json(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.0,
    max_tokens: int = 1024,
) -> dict:
    """
    Like invoke() but expects the model to return a JSON object.
    Strips markdown fences if present and parses to dict.
    Raises ValueError on parse failure.
    """
    raw = invoke(system_prompt, user_prompt, temperature=temperature, max_tokens=max_tokens)

    # Strip ```json ... ``` fences
    text = raw.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        text = "\n".join(lines[1:-1]) if len(lines) > 2 else text

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        logger.error("bedrock_json_parse_failed", raw=raw[:300])
        raise ValueError(f"Model did not return valid JSON: {exc}") from exc
