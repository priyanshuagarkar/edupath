from app.core.exceptions import CourseNotFoundError
from app.core.logging import get_logger
from app.repositories.course_repository import CourseRepository
from app.repositories.plan_repository import PlanRepository
from app.schemas.course import CourseStatus
from app.schemas.study_plan import StudyPlan, StudyPlanItem
from ai.graph.study_plan_graph import run_study_plan_graph

logger = get_logger(__name__)


class StudyPlanService:
    def __init__(self) -> None:
        self._course_repo = CourseRepository()
        self._plan_repo = PlanRepository()

    def generate(self, course_id: str, learner_id: str) -> StudyPlan:
        course = self._course_repo.get_by_id(course_id)
        if not course:
            raise CourseNotFoundError(f"Course {course_id} not found")
        if course.get("status") != CourseStatus.READY.value:
            raise CourseNotFoundError(f"Course {course_id} is not ready")

        logger.info("generating_study_plan", course_id=course_id, learner_id=learner_id)

        result = run_study_plan_graph(course_id, learner_id)

        if result.get("error"):
            raise RuntimeError(f"Study plan generation failed: {result['error']}")

        items = result.get("plan_items", [])
        saved = self._plan_repo.save(learner_id, course_id, items)

        return StudyPlan(
            plan_id=saved["plan_id"],
            course_id=course_id,
            learner_id=learner_id,
            items=[StudyPlanItem(**i) for i in items],
            total_estimated_minutes=saved["total_estimated_minutes"],
            created_at=saved["created_at"],
        )

    def get(self, course_id: str, learner_id: str) -> StudyPlan | None:
        saved = self._plan_repo.get(learner_id, course_id)
        if not saved:
            return None
        return StudyPlan(
            plan_id=saved["plan_id"],
            course_id=course_id,
            learner_id=learner_id,
            items=[StudyPlanItem(**i) for i in saved["items"]],
            total_estimated_minutes=saved["total_estimated_minutes"],
            created_at=saved["created_at"],
        )
