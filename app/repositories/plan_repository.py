import uuid
from datetime import datetime, timezone

import boto3

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class PlanRepository:
    def __init__(self) -> None:
        dynamodb = boto3.resource("dynamodb", **settings.boto3_kwargs)
        self._table = dynamodb.Table(settings.dynamodb_plans_table)

    def save(self, learner_id: str, course_id: str, items: list[dict]) -> dict:
        plan_id = str(uuid.uuid4())
        now = datetime.now(timezone.utc).isoformat()
        total_minutes = sum(i.get("estimated_minutes", 0) for i in items)

        item = {
            "learner_id": learner_id,
            "course_id": course_id,
            "plan_id": plan_id,
            "items": items,
            "total_estimated_minutes": total_minutes,
            "created_at": now,
        }
        self._table.put_item(Item=item)
        logger.info("plan_saved", plan_id=plan_id, learner_id=learner_id)
        return item

    def get(self, learner_id: str, course_id: str) -> dict | None:
        response = self._table.get_item(
            Key={"learner_id": learner_id, "course_id": course_id}
        )
        return response.get("Item")
