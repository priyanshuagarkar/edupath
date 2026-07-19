from typing import Literal
from pydantic import BaseModel


class StudyPlanItem(BaseModel):
    topic: str
    summary: str
    recommended_reading: str
    estimated_minutes: int
    priority: Literal["high", "medium", "low"]


class StudyPlan(BaseModel):
    plan_id: str
    course_id: str
    learner_id: str
    items: list[StudyPlanItem]
    total_estimated_minutes: int
    created_at: str


class AskRequest(BaseModel):
    course_id: str
    question: str


class AskResponse(BaseModel):
    answer: str
    sources: list[str]
    course_id: str
