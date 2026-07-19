from ai.models.embedder import embed_query
from ai.rag.faiss_store import FAISSStore
from app.core.logging import get_logger

logger = get_logger(__name__)


def retrieve(query: str, store: FAISSStore, top_k: int = 5) -> list[dict]:
    query_embedding = embed_query(query)
    results = store.search(query_embedding, top_k=top_k)
    logger.info("retrieval_complete", query_len=len(query), results=len(results))
    return results
