from functools import lru_cache
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

_pipeline = None


def _get_pipeline():
    global _pipeline
    if _pipeline is None:
        from transformers import pipeline
        logger.info("loading_bart_model", model=settings.hf_summarizer_model)
        _pipeline = pipeline(
            "summarization",
            model=settings.hf_summarizer_model,
            device=-1,  # CPU
        )
        logger.info("bart_model_loaded")
    return _pipeline


def summarize(text: str, max_length: int = 200, min_length: int = 50) -> str:
    if len(text.split()) < 30:
        return text

    pipe = _get_pipeline()
    # BART has a 1024-token input limit — truncate to ~3000 chars safely
    truncated = text[:3000]
    result = pipe(truncated, max_length=max_length, min_length=min_length, do_sample=False)
    return result[0]["summary_text"]
