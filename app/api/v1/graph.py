from fastapi import APIRouter, Depends

from app.core.dependencies import UserContext, get_current_user
from app.schemas.graph import KnowledgeGraph, TopicCluster
from app.schemas.shared import ResponseEnvelope
from app.services.graph_service import GraphService

router = APIRouter(prefix="/graph", tags=["knowledge-graph"])


def _graph_service() -> GraphService:
    return GraphService()


@router.get(
    "/{course_id}",
    response_model=ResponseEnvelope[KnowledgeGraph],
    summary="Get (or build) the knowledge graph for a course",
)
def get_graph(
    course_id: str,
    user: UserContext = Depends(get_current_user),
    svc: GraphService = Depends(_graph_service),
) -> ResponseEnvelope[KnowledgeGraph]:
    graph = svc.get_or_build(course_id)
    return ResponseEnvelope(success=True, data=graph)


@router.get(
    "/{course_id}/topics",
    response_model=ResponseEnvelope[list[TopicCluster]],
    summary="Get topic clusters extracted from a course",
)
def get_topics(
    course_id: str,
    user: UserContext = Depends(get_current_user),
    svc: GraphService = Depends(_graph_service),
) -> ResponseEnvelope[list[TopicCluster]]:
    topics = svc.get_topics(course_id)
    return ResponseEnvelope(success=True, data=topics)
