from fastapi import APIRouter, Depends

from app.core.dependencies import UserContext, get_current_user
from app.schemas.shared import ResponseEnvelope
from app.schemas.study_plan import AskRequest, AskResponse
from app.services.ask_service import AskService

router = APIRouter(prefix="/ask", tags=["ask"])


def _service() -> AskService:
    return AskService()


@router.post(
    "",
    response_model=ResponseEnvelope[AskResponse],
    summary="Ask a question about a course using RAG",
)
def ask(
    request: AskRequest,
    user: UserContext = Depends(get_current_user),
    svc: AskService = Depends(_service),
) -> ResponseEnvelope[AskResponse]:
    response = svc.answer(request.course_id, request.question)
    return ResponseEnvelope(success=True, data=response)
