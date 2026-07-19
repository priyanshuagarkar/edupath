import json
import uuid

import boto3

from app.core.config import settings
from app.core.exceptions import CourseNotFoundError, InvalidFileTypeError, FileTooLargeError
from app.core.logging import get_logger
from app.repositories.course_repository import CourseRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.course import CourseResponse, CourseStatus, CourseUploadResponse

logger = get_logger(__name__)

ALLOWED_TYPES = {"application/pdf"}
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20MB


class CourseService:
    def __init__(self) -> None:
        self._courses = CourseRepository()
        self._docs = DocumentRepository()
        self._sqs = boto3.client("sqs", **settings.boto3_kwargs)

    def upload(
        self,
        learner_id: str,
        title: str,
        description: str,
        filename: str,
        content_type: str,
        file_bytes: bytes,
    ) -> CourseUploadResponse:
        if content_type not in ALLOWED_TYPES:
            raise InvalidFileTypeError(f"Only PDF files are supported. Got: {content_type}")
        if len(file_bytes) > MAX_FILE_SIZE:
            raise FileTooLargeError("File exceeds 20MB limit")

        course = self._courses.create(learner_id, title, description)
        course_id = course["course_id"]

        pdf_key = self._docs.upload_pdf(course_id, filename, file_bytes)

        if settings.sqs_ingestion_queue_url:
            self._sqs.send_message(
                QueueUrl=settings.sqs_ingestion_queue_url,
                MessageBody=json.dumps({"course_id": course_id, "pdf_s3_key": pdf_key}),
            )
            logger.info("ingestion_queued", course_id=course_id)
        else:
            # Dev shortcut: process inline when no SQS configured
            logger.warning("sqs_not_configured_processing_inline", course_id=course_id)
            from app.services.ingestion_service import IngestionService
            IngestionService().process(course_id, pdf_key)

        return CourseUploadResponse(
            course_id=course_id,
            status=CourseStatus.INGESTING,
            message="Course uploaded and queued for processing.",
        )

    def get(self, course_id: str, learner_id: str) -> CourseResponse:
        item = self._courses.get_by_id(course_id)
        if item["learner_id"] != learner_id:
            raise CourseNotFoundError(f"Course {course_id} not found")
        return CourseResponse(**item)

    def list(self, learner_id: str) -> list[CourseResponse]:
        items = self._courses.list_by_learner(learner_id)
        return [CourseResponse(**i) for i in items]

    def delete(self, course_id: str, learner_id: str) -> None:
        item = self._courses.get_by_id(course_id)
        if item["learner_id"] != learner_id:
            raise CourseNotFoundError(f"Course {course_id} not found")
        self._courses.delete(course_id)
        self._docs.delete_course_files(course_id)
        logger.info("course_deleted", course_id=course_id)
