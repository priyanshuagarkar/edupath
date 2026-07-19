from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class CourseStatus(str, Enum):
    INGESTING = "INGESTING"
    READY = "READY"
    FAILED = "FAILED"


class CourseCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=1000)


class CourseResponse(BaseModel):
    course_id: str
    learner_id: str
    title: str
    description: str
    status: CourseStatus
    chunk_count: int = 0
    summary: str = ""
    faiss_index_s3_key: str = ""
    created_at: str
    updated_at: str


class CourseUploadResponse(BaseModel):
    course_id: str
    status: CourseStatus
    message: str
