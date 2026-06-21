from src.swe_agent.retrieval.embedding_service import (
    EmbeddingService,
)
from src.swe_agent.retrieval.qdrant_service import (
    QdrantService,
)


class FunctionSelector:
    def __init__(self):

        self.embedder = EmbeddingService()

        self.qdrant = QdrantService()

    def select(
        self,
        issue: str,
        limit: int = 10,
    ):

        embedding = self.embedder.embed(
            issue
        )

        results = self.qdrant.search(
            embedding,
            limit=limit,
        )

        return [
            r.payload
            for r in results
        ]