"""
RAG-based Q&A: retrieve relevant chunks from FAISS, answer with Claude Haiku.
"""

from ai.clients.bedrock_client import invoke
from ai.rag.faiss_store import FAISSStore
from ai.rag.retriever import retrieve
from app.core.exceptions import CourseNotFoundError
from app.core.logging import get_logger
from app.repositories.course_repository import CourseRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.course import CourseStatus
from app.schemas.study_plan import AskResponse

logger = get_logger(__name__)

_SYSTEM_PROMPT = """\
You are a helpful study assistant. Answer the learner's question using ONLY
the provided course content excerpts. Be concise and educational.
If the answer is not in the excerpts, say so honestly — do not fabricate information.
"""

_TOP_K = 5


class AskService:
    def __init__(self) -> None:
        self._course_repo = CourseRepository()
        self._doc_repo = DocumentRepository()

    def answer(self, course_id: str, question: str) -> AskResponse:
        course = self._course_repo.get_by_id(course_id)
        if not course:
            raise CourseNotFoundError(f"Course {course_id} not found")
        if course.get("status") != CourseStatus.READY.value:
            raise CourseNotFoundError(f"Course {course_id} is not ready")

        # Load FAISS index for this course
        index_bytes, meta_bytes = self._doc_repo.download_faiss_index(course_id)
        store = FAISSStore.deserialize(index_bytes, meta_bytes)

        chunks = retrieve(question, store, top_k=_TOP_K)
        sources = [c["text"][:300] for c in chunks if c.get("text")]

        if not sources:
            return AskResponse(
                answer="I could not find relevant content in this course to answer your question.",
                sources=[],
                course_id=course_id,
            )

        context = "\n\n---\n\n".join(sources)
        user_prompt = f"COURSE CONTENT:\n{context}\n\nQUESTION: {question}"

        answer_text = invoke(
            system_prompt=_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=0.2,
            max_tokens=512,
        )

        logger.info("ask_answered", course_id=course_id, question_len=len(question))

        return AskResponse(
            answer=answer_text.strip(),
            sources=sources,
            course_id=course_id,
        )
