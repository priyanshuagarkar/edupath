"""
Plan node: call Claude Haiku via Bedrock to generate a personalised study plan.

Outputs a list of StudyPlanItem dicts written into state["plan_items"].
"""

import json

from ai.clients.bedrock_client import invoke_json
from ai.graph.state import StudyPlanState
from app.core.logging import get_logger

logger = get_logger(__name__)

_SYSTEM_PROMPT = """\
You are an expert educational planner. Your job is to create a personalised study plan
for a learner based on their quiz performance and course content.

Always respond with a valid JSON array of study plan items, no other text.

Each item must have exactly these fields:
{
  "topic": "string — the topic to study",
  "summary": "string — 1-2 sentence explanation of what to focus on",
  "recommended_reading": "string — specific section or concept from the course content",
  "estimated_minutes": integer — realistic study time in minutes (10-60),
  "priority": "high" | "medium" | "low"
}

Priority rules:
- high: topic scored < 40% or not attempted
- medium: topic scored 40-70%
- low: topic scored > 70% but worth reviewing
"""


def _build_user_prompt(gaps: list[str], score_pct: float, context: str) -> str:
    if gaps:
        gap_text = "\n".join(f"- {g}" for g in gaps)
        performance = f"The learner scored {score_pct:.0f}% overall. Weak topics:\n{gap_text}"
    else:
        performance = (
            "The learner has not taken a quiz yet. Create a comprehensive "
            "introductory study plan covering all major topics."
        )

    return f"""\
LEARNER PERFORMANCE:
{performance}

COURSE CONTENT (relevant excerpts):
{context if context else "No content retrieved — create a general plan based on the topics above."}

Generate a study plan as a JSON array. Include 3-7 items ordered by priority (high first).
Focus on the weak topics but include brief reviews of stronger areas too.
"""


def plan_node(state: StudyPlanState) -> StudyPlanState:
    gaps = state.get("gaps", [])
    score_pct = state.get("quiz_score_pct", 0.0)
    context = state.get("retrieved_context", "")

    user_prompt = _build_user_prompt(gaps, score_pct, context)

    try:
        raw = invoke_json(_SYSTEM_PROMPT, user_prompt, temperature=0.3, max_tokens=1500)

        # Model may return a dict with a key, or directly a list
        if isinstance(raw, list):
            plan_items = raw
        elif isinstance(raw, dict):
            plan_items = next(
                (v for v in raw.values() if isinstance(v, list)),
                []
            )
        else:
            plan_items = []

        # Validate and sanitise each item
        sanitised: list[dict] = []
        for item in plan_items:
            if not isinstance(item, dict):
                continue
            sanitised.append({
                "topic": str(item.get("topic", "Unknown"))[:120],
                "summary": str(item.get("summary", ""))[:500],
                "recommended_reading": str(item.get("recommended_reading", ""))[:300],
                "estimated_minutes": int(item.get("estimated_minutes", 15)),
                "priority": item.get("priority", "medium") if item.get("priority") in ("high", "medium", "low") else "medium",
            })

        logger.info("plan_node_done", items=len(sanitised))
        return {**state, "plan_items": sanitised, "error": ""}

    except Exception as exc:
        logger.error("plan_node_failed", error=str(exc))
        return {**state, "plan_items": [], "error": str(exc)}
