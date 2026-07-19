import uuid
from datetime import datetime, timezone

import boto3
from boto3.dynamodb.conditions import Key

from app.core.config import settings
from app.core.exceptions import QuizNotFoundError
from app.core.logging import get_logger

logger = get_logger(__name__)


class QuizRepository:
    def __init__(self) -> None:
        dynamodb = boto3.resource("dynamodb", **settings.boto3_kwargs)
        self._table = dynamodb.Table(settings.dynamodb_quizzes_table)

    def create(self, course_id: str, learner_id: str, questions: list[dict]) -> dict:
        quiz_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        item = {
            "course_id": course_id,
            "quiz_id": quiz_id,
            "learner_id": learner_id,
            "questions": questions,
            "total_questions": len(questions),
            "submitted": False,
            "score_pct": None,
            "correct_count": 0,
            "topic_scores": [],
            "gaps": [],
            "submitted_at": None,
            "created_at": now,
        }
        self._table.put_item(Item=item)
        logger.info("quiz_created", quiz_id=quiz_id, course_id=course_id)
        return item

    def get(self, course_id: str, quiz_id: str) -> dict:
        response = self._table.get_item(Key={"course_id": course_id, "quiz_id": quiz_id})
        item = response.get("Item")
        if not item:
            raise QuizNotFoundError(f"Quiz {quiz_id} not found")
        return item

    def get_latest_for_course(self, course_id: str, learner_id: str) -> dict | None:
        response = self._table.query(
            KeyConditionExpression=Key("course_id").eq(course_id),
        )
        items = [i for i in response.get("Items", []) if i["learner_id"] == learner_id]
        if not items:
            return None
        return sorted(items, key=lambda x: x["created_at"], reverse=True)[0]

    def save_result(
        self,
        course_id: str,
        quiz_id: str,
        score_pct: float,
        correct_count: int,
        topic_scores: list[dict],
        gaps: list[str],
    ) -> None:
        now = datetime.now(timezone.utc).isoformat()
        self._table.update_item(
            Key={"course_id": course_id, "quiz_id": quiz_id},
            UpdateExpression=(
                "SET submitted = :s, score_pct = :sp, correct_count = :cc, "
                "topic_scores = :ts, gaps = :g, submitted_at = :sa"
            ),
            ExpressionAttributeValues={
                ":s": True,
                ":sp": str(round(score_pct, 2)),
                ":cc": correct_count,
                ":ts": topic_scores,
                ":g": gaps,
                ":sa": now,
            },
        )
