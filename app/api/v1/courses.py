from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from fastapi.responses import JSONResponse

from app.core.dependencies import UserContext, get_current_user
from app.schemas.course import CourseResponse, CourseUploadResponse
from app.schemas.shared import ResponseEnvelope
from app.services.course_service import CourseService

router = APIRouter(prefix="/courses", tags=["courses"])


def _service() -> CourseService:
    return CourseService()


@router.post(
    "/upload",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=ResponseEnvelope[CourseUploadResponse],
)
async def upload_course(
    title: str = Form(...),
    description: str = Form(default=""),
    file: UploadFile = File(...),
    user: UserContext = Depends(get_current_user),
    svc: CourseService = Depends(_service),
):
    file_bytes = await file.read()
    result = svc.upload(
        learner_id=user.learner_id,
        title=title,
        description=description,
        filename=file.filename or "upload.pdf",
        content_type=file.content_type or "application/pdf",
        file_bytes=file_bytes,
    )
    return ResponseEnvelope(data=result, message="Course upload started.")


@router.get("", response_model=ResponseEnvelope[list[CourseResponse]])
def list_courses(
    user: UserContext = Depends(get_current_user),
    svc: CourseService = Depends(_service),
):
    courses = svc.list(user.learner_id)
    return ResponseEnvelope(data=courses)


@router.get("/{course_id}", response_model=ResponseEnvelope[CourseResponse])
def get_course(
    course_id: str,
    user: UserContext = Depends(get_current_user),
    svc: CourseService = Depends(_service),
):
    course = svc.get(course_id, user.learner_id)
    return ResponseEnvelope(data=course)


@router.delete("/{course_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_course(
    course_id: str,
    user: UserContext = Depends(get_current_user),
    svc: CourseService = Depends(_service),
):
    svc.delete(course_id, user.learner_id)
