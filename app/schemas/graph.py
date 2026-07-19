from pydantic import BaseModel


class GraphNode(BaseModel):
    id: str
    label: str
    frequency: int
    cluster_id: int = -1


class GraphEdge(BaseModel):
    source: str
    target: str
    weight: int


class TopicCluster(BaseModel):
    cluster_id: int
    label: str
    concepts: list[str]


class KnowledgeGraph(BaseModel):
    course_id: str
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    topics: list[TopicCluster]
    total_concepts: int
    total_edges: int
