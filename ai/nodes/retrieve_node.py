"""
Retrieve node: fetch relevant document chunks from FAISS for each gap topic.

Assembles a context string passed to the plan_node.
"""

from ai.graph.state import StudyPlanState
from ai.rag.faiss_store import FAISSStore
from ai.rag.retriever import retrieve
from app.core.logging import get_logger
from app.repositories.document_repository import DocumentRepository
from app.repositories.course_repository import CourseRepository

logger = get_logger(__name__)

_TOP_K = 3
_MAX_CONTEXT_CHARS = 4000


def retrieve_node(state: StudyPlanState) -> StudyPlanState:
    course_id = state["course_id"]
    gaps = state.get("gaps", [])

    doc_repo = DocumentRepository()

    try:
        index_bytes, meta_bytes = doc_repo.download_faiss_index(course_id)
        store = FAISSStore.deserialize(index_bytes, meta_bytes)
    except Exception as exc:
        logger.warning("faiss_index_unavailable", course_id=course_id, error=str(exc))
        return {**state, "retrieved_context": ""}

    # Build queries: one per gap topic, or a generic overview query
    queries = gaps if gaps else ["main concepts and key topics of this course"]

    passages: list[str] = []
    seen: set[str] = set()

    for query in queries[:6]:  # cap to avoid too many embeddings
        results = retrieve(query, store, top_k=_TOP_K)
        for chunk in results:
            text = chunk.get("text", "").strip()
            if text and text not in seen:
                seen.add(text)
                passages.append(f"[Topic: {query}]\n{text}")

    context = "\n\n---\n\n".join(passages)
    if len(context) > _MAX_CONTEXT_CHARS:
        context = context[:_MAX_CONTEXT_CHARS] + "\n...[truncated]"

    logger.info("retrieve_node_done", passages=len(passages), gaps=len(gaps))
    return {**state, "retrieved_context": context}
