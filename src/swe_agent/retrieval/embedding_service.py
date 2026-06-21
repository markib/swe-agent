import requests

from src.swe_agent.config.config import settings


class EmbeddingService:
    def embed(self, text: str) -> list[float]:
        response = requests.post(
            f"{settings.ollama_base_url}/api/embeddings",
            json={
                "model": settings.embedding_model,
                "prompt": text,
            },
            timeout=120,
        )

        response.raise_for_status()

        return response.json()["embedding"]