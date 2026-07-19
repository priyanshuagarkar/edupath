from langgraph.graph import StateGraph, END

from ai.graph.state import StudyPlanState
from ai.nodes.assess_node import assess_node
from ai.nodes.retrieve_node import retrieve_node
from ai.nodes.plan_node import plan_node
from app.core.logging import get_logger

logger = get_logger(__name__)

_graph = None


def _build_graph() -> StateGraph:
    builder = StateGraph(StudyPlanState)

    builder.add_node("assess", assess_node)
    builder.add_node("retrieve", retrieve_node)
    builder.add_node("plan", plan_node)

    builder.set_entry_point("assess")
    builder.add_edge("assess", "retrieve")
    builder.add_edge("retrieve", "plan")
    builder.add_edge("plan", END)

    return builder.compile()


def get_study_plan_graph():
    global _graph
    if _graph is None:
        _graph = _build_graph()
        logger.info("study_plan_graph_compiled")
    return _graph


def run_study_plan_graph(course_id: str, learner_id: str) -> StudyPlanState:
    graph = get_study_plan_graph()
    initial_state: StudyPlanState = {
        "course_id": course_id,
        "learner_id": learner_id,
        "gaps": [],
        "quiz_score_pct": 0.0,
        "retrieved_context": "",
        "plan_items": [],
        "error": "",
    }
    result = graph.invoke(initial_state)
    logger.info("study_plan_graph_complete", course_id=course_id, items=len(result.get("plan_items", [])))
    return result
