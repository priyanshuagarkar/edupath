from fastapi import APIRouter, Depends, Query

from app.core.dependencies import get_current_user, UserContext
from app.schemas.quiz import QuizResponse, QuizSubmission, QuizResult
from app.schemas.shared import ResponseEnvelope
from app.services.quiz_service import QuizService

router = APIRouter(prefix="/courses", tags=["quizzes"])


def _quiz_service() -> QuizService:
    return QuizService()


@router.get(
    "/{course_id}/quiz",
    response_model=ResponseEnvelope[QuizResponse],
    summary="Generate a quiz for a course",
)
def generate_quiz(
    course_id: str,
    num_questions: int = Query(default=5, ge=1, le=20),
    user: UserContext = Depends(get_current_user),
    svc: QuizService = Depends(_quiz_service),
) -> ResponseEnvelope[QuizResponse]:
    quiz = svc.generate(course_id, user.learner_id, num_questions=num_questions)
    return ResponseEnvelope(success=True, data=quiz)


@router.post(
    "/{course_id}/quiz/{quiz_id}/submit",
    response_model=ResponseEnvelope[QuizResult],
    summary="Submit quiz answers and receive scored results",
)
def submit_quiz(
    course_id: str,
    quiz_id: str,
    submission: QuizSubmission,
    user: UserContext = Depends(get_current_user),
    svc: QuizService = Depends(_quiz_service),
) -> ResponseEnvelope[QuizResult]:
    answers = [a.model_dump() for a in submission.answers]
    result = svc.submit(course_id, quiz_id, user.learner_id, answers)
    return ResponseEnvelope(success=True, data=result)
