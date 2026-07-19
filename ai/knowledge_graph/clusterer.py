"""
Cluster graph nodes into topics using K-Means on sentence-transformer embeddings.

Each cluster becomes a topic. The cluster label is the most frequent concept in it.
"""

import math

import networkx as nx
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import normalize

from ai.models.embedder import embed_texts
from app.core.logging import get_logger
from app.schemas.graph import TopicCluster

logger = get_logger(__name__)

_MIN_CONCEPTS_FOR_CLUSTERING = 6
_MAX_CLUSTERS = 10


def cluster_graph(graph: nx.Graph) -> tuple[nx.Graph, list[TopicCluster]]:
    """
    Assign cluster_id to every node in-place and return topic cluster list.

    Falls back to a single cluster when the graph is too small to cluster.
    """
    nodes = list(graph.nodes())

    if len(nodes) < _MIN_CONCEPTS_FOR_CLUSTERING:
        for node in nodes:
            graph.nodes[node]["cluster_id"] = 0
        single = TopicCluster(
            cluster_id=0,
            label=nodes[0] if nodes else "general",
            concepts=nodes,
        )
        return graph, [single]

    # Embed all concept labels
    embeddings = embed_texts(nodes)
    matrix = normalize(np.array(embeddings), norm="l2")

    # Choose k: sqrt heuristic capped at MAX_CLUSTERS
    k = min(_MAX_CLUSTERS, max(2, math.isqrt(len(nodes))))

    logger.info("clustering_concepts", num_concepts=len(nodes), k=k)

    kmeans = KMeans(n_clusters=k, random_state=42, n_init="auto")
    labels = kmeans.fit_predict(matrix)

    # Write cluster ids back onto graph nodes
    for node, cluster_id in zip(nodes, labels):
        graph.nodes[node]["cluster_id"] = int(cluster_id)

    # Build TopicCluster objects
    clusters: dict[int, list[str]] = {}
    for node, cluster_id in zip(nodes, labels):
        clusters.setdefault(int(cluster_id), []).append(node)

    # Rank concepts within cluster by node frequency (degree as proxy)
    topic_clusters: list[TopicCluster] = []
    for cid, concepts in clusters.items():
        sorted_concepts = sorted(
            concepts,
            key=lambda c: graph.nodes[c].get("frequency", 1),
            reverse=True,
        )
        label = sorted_concepts[0]  # most frequent concept names the topic
        topic_clusters.append(
            TopicCluster(cluster_id=cid, label=label, concepts=sorted_concepts)
        )

    topic_clusters.sort(key=lambda t: t.cluster_id)
    logger.info("clustering_done", num_clusters=len(topic_clusters))
    return graph, topic_clusters
