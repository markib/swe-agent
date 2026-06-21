import sys
from typing import Any, Dict

from src.swe_agent.config.config import settings
from src.swe_agent.core.graph import app
from src.swe_agent.core.state import SWEState
from swe_agent.services.repo_service import RepoService


def main() -> None:
    """Entry point for the SWE-Agent execution loop."""
    
    # 1. Parse command line arguments cleanly
    issue = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "trim_string bug"

    # 2. Initialize state with valid Pydantic schemas (Fixes ValidationError)
    # ✅ BUILD VALID Pydantic STATE (not dict)
    state = SWEState(
        issue=issue,
        context="",
        plan="",
        patch="",
        test_output="",
        tests_passed=False,
        iteration=0,
        max_iterations=settings.max_iterations,
        failing_tests="",
        planner_provider=settings.planner_provider,
        coder_provider=settings.coder_provider,
        reviewer_provider=settings.reviewer_provider,
    )

    # 3. Execute the Graph Workflow
    try:
        print(f"🚀 Starting SWE-Agent framework for issue: '{issue}'...\n")
        result = app.invoke(state)  # IMPORTANT for LangGraph compatibility

        
        print("\n✅ Execution Finished Successfully!\n")
        print("=" * 40)
        print("RESULT:")
        print("=" * 40)
        print(result)
        
    except Exception as e:
        print(f"\n❌ Execution Failed due to an error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()