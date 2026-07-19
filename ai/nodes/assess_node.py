"""
Assess node: load the learner's latest quiz result to extract knowledge gaps.

If no quiz has been submitted, gaps default to all topic clusters from the
knowledge graph so the plan still covers the full course.
"""

from ai.graph.state import StudyPlanState
from app.core.logging import get_logger
from app.repositories.quiz_repository import QuizRepository

logger = get_logger(__name__)


def assess_node(state: StudyPlanState) -> StudyPlanState:
    course_id = state["course_id"]
    learner_id = state["learner_id"]

    repo = QuizRepository()
    quiz = repo.get_latest_for_course(course_id, learner_id)

    if quiz and quiz.get("submitted"):
        gaps: list[str] = quiz.get("gaps", [])
        score_pct: float = float(quiz.get("score_pct") or 0)

        # If learner scored well everywhere, surface mid-scoring topics too
        if not gaps:
            topic_scores: list[dict] = quiz.get("topic_scores", [])
            gaps = [
                ts["topic"]
                for ts in topic_scores
                if float(ts.get("score_pct", 100)) < 80
            ]

        logger.info("assess_node_done", gaps=gaps, score_pct=score_pct)
    else:
        # No quiz yet — plan covers everything
        gaps = []
        score_pct = 0.0
        logger.info("assess_node_no_quiz", course_id=course_id)

    return {**state, "gaps": gaps, "quiz_score_pct": score_pct}
