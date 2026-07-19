import uuid
from datetime import datetime, timezone

import boto3
from boto3.dynamodb.conditions import Key

from app.core.config import settings
from app.core.exceptions import CourseNotFoundError
from app.core.logging import get_logger
from app.schemas.course import CourseStatus

logger = get_logger(__name__)


class CourseRepository:
    def __init__(self) -> None:
        dynamodb = boto3.resource("dynamodb", **settings.boto3_kwargs)
        self._table = dynamodb.Table(settings.dynamodb_courses_table)

    def create(self, learner_id: str, title: str, description: str) -> dict:
        now = datetime.now(timezone.utc).isoformat()
        course_id = str(uuid.uuid4())
        item = {
            "course_id": course_id,
            "sk": "metadata",
            "learner_id": learner_id,
            "title": title,
            "description": description,
            "status": CourseStatus.INGESTING.value,
            "chunk_count": 0,
            "summary": "",
            "faiss_index_s3_key": "",
            "created_at": now,
            "updated_at": now,
        }
        self._table.put_item(Item=item)
        logger.info("course_created", course_id=course_id, learner_id=learner_id)
        return item

    def get_by_id(self, course_id: str) -> dict:
        response = self._table.get_item(Key={"course_id": course_id, "sk": "metadata"})
        item = response.get("Item")
        if not item:
            raise CourseNotFoundError(f"Course {course_id} not found")
        return item

    def list_by_learner(self, learner_id: str) -> list[dict]:
        response = self._table.query(
            IndexName="learner_id-index",
            KeyConditionExpression=Key("learner_id").eq(learner_id),
        )
        return response.get("Items", [])

    def update_status(self, course_id: str, status: CourseStatus) -> None:
        self._table.update_item(
            Key={"course_id": course_id, "sk": "metadata"},
            UpdateExpression="SET #s = :s, updated_at = :u",
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={
                ":s": status.value,
                ":u": datetime.now(timezone.utc).isoformat(),
            },
        )

    def update_after_ingestion(
        self,
        course_id: str,
        chunk_count: int,
        summary: str,
        faiss_index_s3_key: str,
    ) -> None:
        self._table.update_item(
            Key={"course_id": course_id, "sk": "metadata"},
            UpdateExpression=(
                "SET #s = :s, chunk_count = :c, summary = :sm, "
                "faiss_index_s3_key = :f, updated_at = :u"
            ),
            ExpressionAttributeNames={"#s": "status"},
            ExpressionAttributeValues={
                ":s": CourseStatus.READY.value,
                ":c": chunk_count,
                ":sm": summary,
                ":f": faiss_index_s3_key,
                ":u": datetime.now(timezone.utc).isoformat(),
            },
        )

    def delete(self, course_id: str) -> None:
        self._table.delete_item(Key={"course_id": course_id, "sk": "metadata"})
