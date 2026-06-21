from src.swe_agent.retrieval.embedding_service import (
    EmbeddingService,
)

from src.swe_agent.retrieval.qdrant_service import (
    QdrantService,
)


class RetrievalService:
    def __init__(self):
        self.embedder = EmbeddingService()
        self.qdrant = QdrantService()

    def retrieve_functions(
        self,
        issue: str,
        limit: int = 10,
    ):

        embedding = self.embedder.embed(issue)

        return self.qdrant.search(
            embedding,
            limit,
        )