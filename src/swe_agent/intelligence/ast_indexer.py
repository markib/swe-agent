import ast
from pathlib import Path

from swe_agent.models.function_artifact import FunctionArtifact


class _ArtifactVisitor(ast.NodeVisitor):
    def __init__(
        self,
        file_path: str,
        source: str,
    ):
        self.file_path = file_path
        self.source = source

        self.current_class: str | None = None

        self.artifacts: list[FunctionArtifact] = []

    def visit_ClassDef(
        self,
        node: ast.ClassDef,
    ):
        self.artifacts.append(
            FunctionArtifact(
                file_path=self.file_path,
                function_name=node.name,
                class_name=None,
                start_line=node.lineno,
                end_line=node.end_lineno or node.lineno,
                source_code=ast.get_source_segment(
                    self.source,
                    node,
                )
                or "",
                docstring=ast.get_docstring(node) or "",
                symbol_type="class",
            )
        )

        previous = self.current_class
        self.current_class = node.name

        self.generic_visit(node)

        self.current_class = previous

    def visit_FunctionDef(
        self,
        node: ast.FunctionDef,
    ):
        self._add_function(
            node,
            symbol_type="function",
        )

    def visit_AsyncFunctionDef(
        self,
        node: ast.AsyncFunctionDef,
    ):
        self._add_function(
            node,
            symbol_type="async_function",
        )

    def _add_function(
        self,
        node: ast.FunctionDef | ast.AsyncFunctionDef,
        symbol_type: str,
    ):
        self.artifacts.append(
            FunctionArtifact(
                file_path=self.file_path,
                function_name=node.name,
                class_name=self.current_class,
                start_line=node.lineno,
                end_line=node.end_lineno or node.lineno,
                source_code=ast.get_source_segment(
                    self.source,
                    node,
                )
                or "",
                docstring=ast.get_docstring(node) or "",
                symbol_type=(
                    "method"
                    if self.current_class
                    else symbol_type
                ),
            )
        )

        self.generic_visit(node)
        
class ASTIndexer:
    """
    Extract functions, methods, async functions and classes
    from Python source files.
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

        visitor = _ArtifactVisitor(
            file_path=file_path,
            source=source,
        )

        visitor.visit(tree)

        return visitor.artifacts