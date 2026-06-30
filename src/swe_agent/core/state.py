from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Optional
from src.swe_agent.models.plan import Plan
from src.swe_agent.core.runtime import RuntimeContext


class SWEState(BaseModel):
    issue: str

    subtasks: List[str] = Field(default_factory=list)

    repo_files: List[str] = Field(default_factory=list)
    selected_files: List[str] = Field(default_factory=list)

    plan: Optional[Plan] = None
    failure_analysis: str = ""

    patch: str = ""

    iteration: int = 0
    max_iterations: int = 10

    failing_tests: str = ""
    test_output: str = ""
    tests_passed: bool = False

    qdrant_results: List[dict] = Field(default_factory=list)

    # ⚠️ runtime dependencies (DO NOT serialize)
    # runtime: Optional[RuntimeContext] = Field(default=None, exclude=True)
    
    planner_provider: str = ""
    coder_provider: str = ""
    reviewer_provider: str = ""
    embedder_provider: str = ""

    # 🔥 IMPORTANT: allow external Python objects
    model_config = ConfigDict(arbitrary_types_allowed=True)