import sys

from src.swe_agent.config.config import settings
from src.swe_agent.core.graph import app
from src.swe_agent.core.state import SWEState
from src.swe_agent.services.repo_service import RepoService
from typing import Any, Dict, List
import json
from textwrap import shorten
from src.swe_agent.core.kernel import get_runtime
from src.swe_agent.retrieval.container import Container


def print_header(title: str):
    print("\n" + "=" * 80)
    print(f"{title:^80}")
    print("=" * 80)


def print_kv_table(data: Dict[str, Any]):
    """Print key-value summary table"""
    print("\n📊 SUMMARY")
    print("-" * 80)
    
    for k, v in data.items():
        if isinstance(v, (dict, list)):
            v = json.dumps(v, indent=2)
        print(f"{k:<25} {str(v)[:120]}")


def print_file_tree(files: List[str]):
    """Print repo file list in readable form"""
    print("\n📁 FILES SCANNED")
    print("-" * 80)

    for f in files[:50]:
        print(f" - {f}")

    if len(files) > 50:
        print(f"\n... and {len(files) - 50} more files")


def print_agent_flow(state: Dict[str, Any]):
    """Extract and show agent execution flow"""
    print("\n🤖 AGENT FLOW")
    print("-" * 80)

    flow = [
        ("planner_provider", "Planner"),
        ("coder_provider", "Coder"),
        ("reviewer_provider", "Reviewer"),
        ("embedder_provider", "Embedder"),
    ]

    for key, label in flow:
        if key in state:
            print(f"{label:<12}: {state[key]}")


def print_patch(patch: str):
    print("\n🧩 GENERATED PATCH")
    print("-" * 80)

    if not patch:
        print("No patch generated")
        return

    print(shorten(patch, width=2000, placeholder="\n... (truncated)"))


def print_test_results(test_output: str):
    print("\n🧪 TEST RESULTS")
    print("-" * 80)
    print(test_output.strip())

def render(state: Dict[str, Any]):
    print_header("🚀 SWE-AGENT EXECUTION REPORT")

    # Core summary
    summary = {
        "Issue": state.get("issue"),
        "Status": "SUCCESS" if state.get("tests_passed") else "FAILED",
        "Iterations": f"{state.get('iteration', 0)} / {state.get('max_iterations', 0)}",
        "Subtasks": len(state.get("subtasks", [])),
    }

    print_kv_table(summary)

    # Agent providers
    print_agent_flow(state)

    # Files
    if state.get("repo_files"):
        print_file_tree(state["repo_files"])

    # Patch
    print_patch(state.get("patch", ""))

    # Tests
    print_test_results(state.get("test_output", ""))

    print("\n" + "=" * 80)
    print("🏁 END REPORT")
    print("=" * 80 + "\n")

def main():
    issue = " ".join(sys.argv[1:]) or "trim_string bug"
    container = Container()
    repo_service = RepoService()
    runtime = get_runtime()

    # build clean state object
    state_model = SWEState(
        issue=issue,
        repo_files=runtime.repo.list_files(),
        planner_provider=settings.planner_provider,
        coder_provider=settings.coder_provider,
        reviewer_provider=settings.reviewer_provider,
        embedder_provider=settings.embedding_provider,
        runtime=runtime
    )

    print(f"🚀 Starting SWE-Agent: {issue}")
    
    final_state = app.invoke(state_model)

    if isinstance(final_state, SWEState):
        render(final_state.model_dump())
    else:
        render(final_state)

if __name__ == "__main__":
    main()