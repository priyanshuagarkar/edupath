from typing import TypedDict


class StudyPlanState(TypedDict):
    course_id: str
    learner_id: str
    # Populated by assess_node
    gaps: list[str]
    quiz_score_pct: float
    # Populated by retrieve_node
    retrieved_context: str
    # Populated by plan_node
    plan_items: list[dict]
    error: str
