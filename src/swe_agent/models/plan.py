from pydantic import BaseModel, Field


class Plan(BaseModel):
    root_cause: str = ""

    files_to_modify: list[str] = Field(
        default_factory=list
    )

    fix_strategy: list[str] = Field(default_factory=list)

    confidence: float = 0.0