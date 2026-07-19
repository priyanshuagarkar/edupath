"""
Build a NetworkX concept co-occurrence graph from document chunks.

Nodes  = concepts (noun phrases / named entities)
Edges  = two concepts appeared in the same chunk (weight = co-occurrence count)

Only concepts with global frequency >= min_freq are included as nodes.
"""

import itertools

import networkx as nx

from ai.knowledge_graph.extractor import extract_concepts, extract_concepts_per_chunk
from app.core.logging import get_logger

logger = get_logger(__name__)


def build_graph(chunks: list[dict], min_freq: int = 2, max_nodes: int = 150) -> nx.Graph:
    """
    Return an undirected weighted graph for the given document chunks.
    """
    # Global frequency map — used to filter low-signal concepts
    freq = extract_concepts(chunks)

    if not freq:
        logger.warning("no_concepts_extracted", chunk_count=len(chunks))
        return nx.Graph()

    # Keep top-N by frequency to avoid oversized graphs
    top_concepts: set[str] = set(
        sorted(freq, key=lambda c: freq[c], reverse=True)[:max_nodes]
    )

    # Per-chunk concept sets for co-occurrence
    chunk_concepts = extract_concepts_per_chunk(chunks)

    graph = nx.Graph()

    # Add nodes with frequency attribute
    for concept in top_concepts:
        graph.add_node(concept, frequency=freq[concept], label=concept)

    # Add edges: every pair of concepts in the same chunk
    for concepts in chunk_concepts:
        relevant = concepts & top_concepts
        for a, b in itertools.combinations(sorted(relevant), 2):
            if graph.has_edge(a, b):
                graph[a][b]["weight"] += 1
            else:
                graph.add_edge(a, b, weight=1)

    # Prune very weak edges (weight == 1 and many edges exist)
    if graph.number_of_edges() > 500:
        weak = [(u, v) for u, v, d in graph.edges(data=True) if d["weight"] == 1]
        graph.remove_edges_from(weak)

    logger.info(
        "graph_built",
        nodes=graph.number_of_nodes(),
        edges=graph.number_of_edges(),
    )
    return graph


def graph_to_dict(graph: nx.Graph) -> dict:
    """Serialize graph to a JSON-safe dict for DynamoDB storage."""
    return {
        "nodes": [
            {
                "id": n,
                "label": n,
                "frequency": d.get("frequency", 1),
                "cluster_id": d.get("cluster_id", -1),
            }
            for n, d in graph.nodes(data=True)
        ],
        "edges": [
            {"source": u, "target": v, "weight": d.get("weight", 1)}
            for u, v, d in graph.edges(data=True)
        ],
    }


def dict_to_graph(data: dict) -> nx.Graph:
    """Deserialize from the dict produced by graph_to_dict."""
    graph = nx.Graph()
    for node in data.get("nodes", []):
        graph.add_node(
            node["id"],
            label=node["label"],
            frequency=node["frequency"],
            cluster_id=node.get("cluster_id", -1),
        )
    for edge in data.get("edges", []):
        graph.add_edge(edge["source"], edge["target"], weight=edge["weight"])
    return graph
