from src.swe_agent.intelligence.repository_indexer import (
    RepositoryIndexer,
)
from src.swe_agent.retrieval.embedding_service import (
    EmbeddingService,
)
from src.swe_agent.retrieval.qdrant_service import (
    QdrantService,
)


class IndexingService:
    def __init__(self):

        self.repo = RepositoryIndexer()

        self.embedder = EmbeddingService()

        self.qdrant = QdrantService()

    def build_index(self):

        functions = self.repo.index_repository()

        sample_vector = self.embedder.embed(
            "hello"
        )

        self.qdrant.create_collection(
            len(sample_vector)
        )

        for idx, function in enumerate(functions):

            vector = self.embedder.embed(
                function.source_code
            )

            self.qdrant.upsert_function(
                idx,
                vector,
                function,
            )

        return len(functions)