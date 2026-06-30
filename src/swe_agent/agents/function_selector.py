from src.swe_agent.retrieval.container import Container


class FunctionSelector:
    def __init__(self):
        container = Container()

        self.embedder = container.embedder
        self.qdrant = container.qdrant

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