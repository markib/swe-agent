from typing import TypedDict, List
from pydantic import Field

from src.swe_agent.models.plan import Plan
from src.swe_agent.retrieval.embedding_service import EmbeddingService
from src.swe_agent.retrieval.qdrant_service import QdrantService



class SWEState(TypedDict):
    # User request
    issue: str

    # decomposition
    subtasks: List[str] 

    # Context
    repo_files: List[str] 
    selected_files: List[str] 

    # Planning
    plan: Plan | None = None
    failure_analysis: str = ""

    # Generated patch
    patch: str

    # Self-healing loop
    iteration: int
    max_iterations: int

    # Test information
    failing_tests: str
    test_output: str
    tests_passed: bool

    # Memory + retrieval
    qdrant_results: List[dict] = Field(default_factory=list)
  

    # Providers
    planner_provider: str
    coder_provider: str
    reviewer_provider: str
    embedder_provider: str 