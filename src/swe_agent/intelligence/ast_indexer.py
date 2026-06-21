import ast
from pathlib import Path

from swe_agent.models.function_artifact import FunctionArtifact


class ASTIndexer:
    """
    Extract functions/classes from Python files.

    Produces function-level artifacts for:
    - semantic search
    - dependency graph
    - patch targeting
    """

    def index_file(
        self,
        file_path: str,
    ) -> list[FunctionArtifact]:

        path = Path(file_path)

        source = path.read_text(
            encoding="utf-8",
            errors="ignore",
        )

        tree = ast.parse(source)

        artifacts: list[FunctionArtifact] = []

        for node in ast.walk(tree):

            if not isinstance(
                node,
                (
                    ast.FunctionDef,
                    ast.AsyncFunctionDef,
                ),
            ):
                continue

            start = node.lineno
            end = getattr(node, "end_lineno", start)

            lines = source.splitlines()

            code = "\n".join(
                lines[start - 1 : end]
            )

            artifacts.append(
                FunctionArtifact(
                    file_path=file_path,
                    function_name=node.name,
                    start_line=start,
                    end_line=end,
                    source_code=code,
                    embedding_id="",
                )
            )

        return artifacts