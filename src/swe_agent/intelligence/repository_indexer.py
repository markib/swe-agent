import hashlib

from swe_agent.services.repo_service import RepoService
from swe_agent.retrieval.container import  Container
from swe_agent.intelligence.ast_indexer import ASTIndexer


class RepositoryIndexer:
    def __init__(self):
        self.repo = RepoService()
        container = Container()
        self.embedder = container.embedder
        self.qdrant = container.qdrant
        self.indexer = ASTIndexer()

    def index_repository(self):

        files = self.repo.list_files()

        first = True

        for file in files:

            if not file.endswith(".py"):
                continue

            try:
                content = self.repo.read_file(file)

                functions = self.indexer.extract(
                    file,
                    content,
                )

                for artifact in functions:

                    vector = self.embedder.embed(
                        artifact.source_code
                    )

                    if first:
                        self.qdrant.create_collection(
                            len(vector)
                        )
                        first = False

                    point_id = int(
                        hashlib.md5(
                            (
                                artifact.file_path
                                + artifact.function_name
                            ).encode()
                        ).hexdigest(),
                        16,
                    ) % (10**12)

                    self.qdrant.upsert_function(
                        point_id,
                        vector,
                        artifact,
                    )

            except Exception as e:
                print(f"Index error: {file}: {e}")