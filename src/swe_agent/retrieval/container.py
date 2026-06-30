from .embedding_service import EmbeddingService
from .qdrant_service import QdrantService

class Container:
    def __init__(self):
        self.embedder = EmbeddingService()
        self.qdrant = QdrantService()