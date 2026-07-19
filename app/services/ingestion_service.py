from app.core.logging import get_logger
from app.repositories.course_repository import CourseRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.course import CourseStatus

logger = get_logger(__name__)


class IngestionService:
    def __init__(self) -> None:
        self._courses = CourseRepository()
        self._docs = DocumentRepository()

    def process(self, course_id: str, pdf_s3_key: str) -> None:
        logger.info("ingestion_started", course_id=course_id)
        try:
            self._courses.update_status(course_id, CourseStatus.INGESTING)

            # 1 — Download PDF
            pdf_bytes = self._docs.download_pdf(pdf_s3_key)

            # 2 — Chunk
            from ai.rag.chunker import build_chunks
            chunks = build_chunks(pdf_bytes)
            if not chunks:
                raise ValueError("No text could be extracted from PDF")

            # 3 — Embed all chunks
            from ai.models.embedder import embed_texts
            texts = [c["text"] for c in chunks]
            embeddings = embed_texts(texts)

            # 4 — Build FAISS index
            from ai.rag.faiss_store import FAISSStore
            store = FAISSStore()
            store.build(chunks, embeddings)

            # 5 — Persist index to S3
            index_bytes, meta_bytes = store.serialize()
            faiss_key = self._docs.upload_faiss_index(course_id, index_bytes, meta_bytes)

            # 6 — Summarize full text (first 3 pages)
            full_text = " ".join(c["text"] for c in chunks[:12])
            from ai.models.summarizer import summarize
            summary = summarize(full_text)

            # 7 — Update DynamoDB
            self._courses.update_after_ingestion(
                course_id=course_id,
                chunk_count=len(chunks),
                summary=summary,
                faiss_index_s3_key=faiss_key,
            )
            logger.info("ingestion_complete", course_id=course_id, chunks=len(chunks))

        except Exception as exc:
            logger.error("ingestion_failed", course_id=course_id, error=str(exc))
            self._courses.update_status(course_id, CourseStatus.FAILED)
            raise
