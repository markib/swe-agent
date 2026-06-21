# swe_agent/container.py

from src.swe_agent.retrieval.embedding_service import EmbeddingService
from src.swe_agent.retrieval.qdrant_service import QdrantService

embedder = EmbeddingService()
qdrant = QdrantService()