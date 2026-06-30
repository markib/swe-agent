from dataclasses import dataclass
from pathlib import Path
import json

from src.swe_agent.retrieval.embedding_service import EmbeddingService
from src.swe_agent.retrieval.qdrant_service import QdrantService
from src.swe_agent.services.repo_service import RepoService



PERSIST_PATH = Path(".swe_memory")


@dataclass
class RuntimeContext:
    embedder: EmbeddingService
    qdrant: QdrantService
    repo: RepoService


    # -----------------------------
    # MEMORY CACHE FLAGS
    # -----------------------------
    enable_persistence: bool = True

    # -----------------------------
    # INTERNAL CACHE
    # -----------------------------
    _repo_cache: dict | None = None
    _ast_cache: dict | None = None

    # =========================================================
    # INIT MEMORY SYSTEM
    # =========================================================
    def init_memory(self):
        PERSIST_PATH.mkdir(exist_ok=True)

        self._repo_cache = self._load_cache("repo_cache.json")
        self._ast_cache = self._load_cache("ast_cache.json")

    # =========================================================
    # REPO MEMORY (PERSISTENT)
    # =========================================================
    def get_repo_files(self):
        if self._repo_cache:
            return self._repo_cache["files"]

        files = self.repo.list_files()
        self._repo_cache = {"files": files}
        self._save_cache("repo_cache.json", self._repo_cache)
        return files

    # =========================================================
    # AST MEMORY (PERSISTENT INDEX)
    # =========================================================
    def get_ast_index(self, indexer):
        if self._ast_cache:
            return self._ast_cache

        artifacts = indexer.index_repo(self.get_repo_files())

        data = {
            "artifacts": [a.model_dump() for a in artifacts]
        }

        self._ast_cache = data
        self._save_cache("ast_cache.json", data)

        return artifacts

    # =========================================================
    # VECTOR MEMORY HOOK
    # =========================================================
    def store_embedding(self, artifact):
        vector = self.embedder.encode(artifact.source_code)

        self.qdrant.upsert(
            id=artifact.file_path + ":" + artifact.function_name,
            vector=vector,
            payload=artifact.model_dump(),
        )

    # =========================================================
    # CACHE HELPERS
    # =========================================================
    def _load_cache(self, name: str):
        path = PERSIST_PATH / name

        if path.exists():
            return json.loads(path.read_text())

        return None

    def _save_cache(self, name: str, data):
        path = PERSIST_PATH / name
        path.write_text(json.dumps(data, indent=2))