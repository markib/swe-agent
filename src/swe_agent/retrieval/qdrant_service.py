from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
)

from src.swe_agent.config.config import settings
from swe_agent.models.function_artifact import FunctionArtifact


class QdrantService:
    def __init__(self):
        self.collection = settings.qdrant_collection

        self.client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key,
        )

    def create_collection(
        self,
        vector_size: int,
    ):

        collections = {
            c.name
            for c in self.client.get_collections().collections
        }

        if self.collection in collections:
            return

        self.client.create_collection(
            collection_name=self.collection,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )

    def upsert_function(
        self,
        point_id: int,
        vector: list[float],
        artifact: FunctionArtifact,
    ):

        self.client.upsert(
            collection_name=self.collection,
            points=[
                PointStruct(
                    id=point_id,
                    vector=vector,
                    payload={
                        "file_path": artifact.file_path,
                        "function_name": artifact.function_name,
                        "class_name": artifact.class_name,
                        "start_line": artifact.start_line,
                        "end_line": artifact.end_line,
                        "source": artifact.source_code,
                    },
                )
            ],
        )

    def search(
        self,
        embedding: list[float],
        limit: int = 10,
    ):

        return self.client.search(
            collection_name=self.collection,
            query_vector=embedding,
            limit=limit,
            with_payload=True,
        )