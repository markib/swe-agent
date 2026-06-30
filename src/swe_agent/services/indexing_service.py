from typing import List

from src.swe_agent.intelligence.ast_indexer import ASTIndexer
from src.swe_agent.core.runtime import RuntimeContext


class IndexingService:
    """
    Unified indexing layer:
    - AST extraction
    - Embedding generation
    - Vector DB storage (Qdrant)
    """

    def __init__(self, runtime: RuntimeContext):
        self.runtime = runtime

        self.repo_indexer = ASTIndexer()
        self.embedder = runtime.embedder
        self.qdrant = runtime.qdrant

    # =========================================================
    # BUILD FULL INDEX
    # =========================================================
    def build_index(self, repo_files: List[str]) -> int:
        """
        Index entire repository:
        1. Extract AST artifacts
        2. Embed functions
        3. Store in Qdrant
        """

        # Step 1: Extract AST artifacts
        artifacts = self._extract_artifacts(repo_files)

        if not artifacts:
            return 0

        # Step 2: Ensure vector collection exists
        sample_vector = self.embedder.encode(artifacts[0].source_code)
        self.qdrant.create_collection(len(sample_vector))

        # Step 3: Store embeddings
        for idx, artifact in enumerate(artifacts):
            vector = self.embedder.encode(artifact.source_code)

            self.qdrant.upsert_function(
                id=self._make_id(artifact),
                vector=vector,
                payload=artifact.model_dump(),
            )

        return len(artifacts)

    # =========================================================
    # CONTEXT BUILDER (FOR PLANNER)
    # =========================================================
    def build_context(
        self,
        query: str,
        repo_files: List[str],
        limit: int = 10,
    ) -> str:

        artifacts = self._extract_artifacts(repo_files)

        # Check if this is a "create" task
        is_create_task = any(word in query.lower() for word in ['create', 'new', 'add', 'implement'])

        if is_create_task and not artifacts:
            # For create tasks with no existing code, provide a creation context
            return self._build_creation_context(query, repo_files)    

        # simple fallback retrieval (can upgrade to Qdrant later)
        relevant = [
            a for a in artifacts
            if query.lower() in a.source_code.lower()
            or query.lower() in a.function_name.lower()
            or any(word in a.function_name.lower() for word in query.lower().split())
        ][:limit]

        # If still no relevant artifacts but we have artifacts, return the most recent ones
        if not relevant and artifacts:
            relevant = artifacts[:limit]

        # If we still have no context, build a creation context
        if not relevant:
            return self._build_creation_context(query, repo_files)

        return "\n\n".join(
            self._format_artifact(a)
            for a in relevant
        )

    def _build_creation_context(self, query: str, repo_files: List[str]) -> str:
        """
        Build context for creating new files/features.
        """
        # Check what kind of file to create
        python_files = [f for f in repo_files if f.endswith('.py')]
        
        context_parts = [
            f"TASK: {query}",
            "",
            "ACTION: Create new Python file",
            "",
            f"EXISTING PYTHON FILES: {', '.join(python_files[:5]) if python_files else 'None'}",
            "",
            "INSTRUCTIONS:",
            f"1. Create a new Python file for: {query}",
            "2. Include proper class/function definitions",
            "3. Add docstrings and type hints",
            "4. Include error handling where appropriate",
            "5. Follow Python best practices",
            "",
            "If creating a calculator app:",
            "- Create a Calculator class",
            "- Methods: add, subtract, multiply, divide",
            "- Handle division by zero",
            "- Include example usage in __main__",
        ]
        
        return "\n".join(context_parts)    

    # =========================================================
    # INTERNAL: AST EXTRACTION
    # =========================================================
    def _extract_artifacts(self, repo_files: List[str]):
        all_artifacts = []

        for file in repo_files:
            if not file.endswith(".py"):
                continue

            try:
                artifacts = self.repo_indexer.index_file(file)
                all_artifacts.extend(artifacts)
            except Exception:
                # skip broken files safely
                continue

        return all_artifacts

    # =========================================================
    # INTERNAL: ID GENERATION
    # =========================================================
    def _make_id(self, artifact):
        return f"{artifact.file_path}:{artifact.function_name}"

    # =========================================================
    # INTERNAL: FORMATTER
    # =========================================================
    def _format_artifact(self, a):
        return f"""
FILE: {a.file_path}
FUNCTION: {a.function_name}
CLASS: {a.class_name or 'None'}
TYPE: {a.symbol_type}

CODE:
{a.source_code}
""".strip()