from pydantic import BaseModel


class Patch(BaseModel):
    file_path: str
    diff: str

    valid: bool = False
    applied: bool = False

    error: str = ""