from pydantic import BaseModel, Field
from typing import Optional


class FunctionArtifact(BaseModel):
    """
    Represents an indexed function or method extracted from source code.
    """

    file_path: str
    function_name: str

    start_line: int
    end_line: int

    source_code: str

    class_name: Optional[str] = None

    docstring: str = ""

    embedding_id: str = ""

    language: str = "python"

    symbol_type: str = "function"

    score: float = Field(default=0.0)

    @property
    def qualified_name(self) -> str:
        if self.class_name:
            return f"{self.class_name}.{self.function_name}"

        return self.function_name

    @property
    def line_count(self) -> int:
        return self.end_line - self.start_line + 1