import json
from decimal import Decimal

import boto3

from ai.knowledge_graph.clusterer import cluster_graph
from ai.knowledge_graph.graph_builder import build_graph, graph_to_dict, dict_to_graph
from ai.rag.chunker import build_chunks
from app.core.config import settings
from app.core.exceptions import CourseNotFoundError
from app.core.logging import get_logger
from app.repositories.course_repository import CourseRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.graph import GraphEdge, GraphNode, KnowledgeGraph, TopicCluster
from app.schemas.course import CourseStatus

logger = get_logger(__name__)

_GRAPH_SK = "GRAPH"


class GraphService:
    def __init__(self) -> None:
        self._course_repo = CourseRepository()
        self._doc_repo = DocumentRepository()
        dynamodb = boto3.resource("dynamodb", **settings.boto3_kwargs)
        self._table = dynamodb.Table(settings.dynamodb_courses_table)

    # ── Public API ─────────────────────────────────────────────────────────────

    def get_or_build(self, course_id: str) -> KnowledgeGraph:
        """Return cached graph from DynamoDB or build it fresh from the PDF."""
        cached = self._load_cached(course_id)
        if cached:
            logger.info("graph_cache_hit", course_id=course_id)
            return cached

        return self._build_and_cache(course_id)

    def get_topics(self, course_id: str) -> list[TopicCluster]:
        graph = self.get_or_build(course_id)
        return graph.topics

    # ── Internal ───────────────────────────────────────────────────────────────

    def _build_and_cache(self, course_id: str) -> KnowledgeGraph:
        course = self._course_repo.get_by_id(course_id)
        if not course:
            raise CourseNotFoundError(f"Course {course_id} not found")
        if course.get("status") != CourseStatus.READY.value:
            raise CourseNotFoundError(f"Course {course_id} is not ready")

        logger.info("building_knowledge_graph", course_id=course_id)

        pdf_bytes = self._doc_repo.download_pdf(course["pdf_s3_key"])
        chunks = build_chunks(pdf_bytes)

        nx_graph = build_graph(chunks)
        nx_graph, topics = cluster_graph(nx_graph)
        graph_dict = graph_to_dict(nx_graph)

        knowledge_graph = KnowledgeGraph(
            course_id=course_id,
            nodes=[GraphNode(**n) for n in graph_dict["nodes"]],
            edges=[GraphEdge(**e) for e in graph_dict["edges"]],
            topics=topics,
            total_concepts=len(graph_dict["nodes"]),
            total_edges=len(graph_dict["edges"]),
        )

        self._persist(course_id, knowledge_graph)
        return knowledge_graph

    def _persist(self, course_id: str, kg: KnowledgeGraph) -> None:
        """Store serialized graph in the courses table under sk=GRAPH."""
        payload = json.dumps(kg.model_dump(), default=str)
        self._table.put_item(
            Item={
                "course_id": course_id,
                "sk": _GRAPH_SK,
                "graph_json": payload,
            }
        )
        logger.info("graph_persisted", course_id=course_id)

    def _load_cached(self, course_id: str) -> KnowledgeGraph | None:
        response = self._table.get_item(
            Key={"course_id": course_id, "sk": _GRAPH_SK}
        )
        item = response.get("Item")
        if not item:
            return None
        data = json.loads(item["graph_json"])
        return KnowledgeGraph(**data)
