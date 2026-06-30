from src.swe_agent.retrieval.container import Container


class RetrievalService:
    def __init__(self):
        container = Container()
        self.embedder = container.embedder
        self.qdrant = container.qdrant

    def retrieve_functions(
        self,
        issue: str,
        limit: int = 10,
    ):

        embedding = self.embedder.embed(issue)

        return self.qdrant.search(
            embedding,
            limit=limit,
        )