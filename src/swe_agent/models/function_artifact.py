from pydantic import BaseModel


class FunctionArtifact(BaseModel):
    file_path: str

    function_name: str

    start_line: int
    end_line: int

    source_code: str

    embedding_id: str = ""