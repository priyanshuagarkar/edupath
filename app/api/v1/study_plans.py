from fastapi import APIRouter, Depends

from app.core.dependencies import UserContext, get_current_user
from app.core.exceptions import CourseNotFoundError
from app.schemas.shared import ResponseEnvelope
from app.schemas.study_plan import StudyPlan
from app.services.study_plan_service import StudyPlanService

router = APIRouter(prefix="/plans", tags=["study-plans"])


def _service() -> StudyPlanService:
    return StudyPlanService()


@router.post(
    "/{course_id}",
    response_model=ResponseEnvelope[StudyPlan],
    summary="Generate a personalised study plan for a course",
)
def generate_plan(
    course_id: str,
    user: UserContext = Depends(get_current_user),
    svc: StudyPlanService = Depends(_service),
) -> ResponseEnvelope[StudyPlan]:
    plan = svc.generate(course_id, user.learner_id)
    return ResponseEnvelope(success=True, data=plan)


@router.get(
    "/{course_id}",
    response_model=ResponseEnvelope[StudyPlan | None],
    summary="Retrieve the latest study plan for a course",
)
def get_plan(
    course_id: str,
    user: UserContext = Depends(get_current_user),
    svc: StudyPlanService = Depends(_service),
) -> ResponseEnvelope[StudyPlan | None]:
    plan = svc.get(course_id, user.learner_id)
    return ResponseEnvelope(success=True, data=plan)
