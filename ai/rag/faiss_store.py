import io
import pickle
import numpy as np
from app.core.logging import get_logger

logger = get_logger(__name__)


class FAISSStore:
    def __init__(self) -> None:
        import faiss
        self._faiss = faiss
        self._index = None
        self._chunks: list[dict] = []  # {"text": ..., "page": ..., "chunk_idx": ...}

    def build(self, chunks: list[dict], embeddings: list[list[float]]) -> None:
        vectors = np.array(embeddings, dtype=np.float32)
        dim = vectors.shape[1]
        self._index = self._faiss.IndexFlatIP(dim)  # Inner product = cosine for normalized vectors
        self._index.add(vectors)
        self._chunks = chunks
        logger.info("faiss_index_built", num_chunks=len(chunks), dim=dim)

    def search(self, query_embedding: list[float], top_k: int = 5) -> list[dict]:
        if self._index is None or self._index.ntotal == 0:
            return []
        query = np.array([query_embedding], dtype=np.float32)
        scores, indices = self._index.search(query, min(top_k, self._index.ntotal))
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx >= 0:
                chunk = dict(self._chunks[idx])
                chunk["score"] = float(score)
                results.append(chunk)
        return results

    def serialize(self) -> tuple[bytes, bytes]:
        import faiss
        buffer = io.BytesIO()
        faiss.write_index(self._index, faiss.PyCallbackIOWriter(buffer.write))
        index_bytes = buffer.getvalue()
        meta_bytes = pickle.dumps(self._chunks)
        return index_bytes, meta_bytes

    @classmethod
    def deserialize(cls, index_bytes: bytes, meta_bytes: bytes) -> "FAISSStore":
        import faiss
        store = cls()
        buffer = io.BytesIO(index_bytes)
        store._index = faiss.read_index(faiss.PyCallbackIOReader(buffer.read))
        store._chunks = pickle.loads(meta_bytes)
        return store
