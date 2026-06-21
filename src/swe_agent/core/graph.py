from typing import Any
from langgraph.graph import StateGraph, END

from src.swe_agent.intelligence import ast_indexer
from src.swe_agent.core.state import SWEState

from src.swe_agent.retrieval.container import embedder, qdrant
from swe_agent.services.repo_service import RepoService
from swe_agent.services.patch_service import PatchService
from src.swe_agent.execution.execution_service import ExecutionService

from swe_agent.agents.planner import run_planner
from swe_agent.agents.coder import generate_patch
from swe_agent.agents.reviewer import review

repo = RepoService()
patcher = PatchService()
executor = ExecutionService()


# --------------------
# NODES
# --------------------

def load_context(state: SWEState) -> dict[str, Any]:
    files = repo.list_files()

    ranked = []

    issue_words = set(state["issue"].lower().split())

    for f in files:
        if not f.endswith(".py"):
            continue

        content = repo.read_file(f)

        score = sum(1 for w in issue_words if w in content.lower())
        ranked.append((score, f, content))

    ranked.sort(reverse=True)

    context_blocks = [
        f"FILE: {f}\n{content}"
        for _, f, content in ranked[:5]
    ]

    return {"context": "\n\n".join(context_blocks)}

def planner_node(state: SWEState) -> SWEState:
    state["plan"] = run_planner(state)
    return state

def coder_node(state: SWEState) -> dict[str, Any]:
    return {
        "patch": generate_patch(state)
    }

def apply_patch_node(state: SWEState) -> dict[str, Any]:
    try:
        patcher.apply_patch("target_file.py", state["patch"])
        return {}
    except Exception as e:
        return {
            "test_output": str(e),
            "tests_passed": False
        }


def test_node(state: SWEState) -> dict[str, Any]:
    passed, output = executor.run_tests()

    return {
        "tests_passed": passed,
        "test_output": output
    }

def reviewer_node(state: SWEState) -> dict[str, Any]:
    result = review(state)

    return {
        "tests_passed": result
    }

def increment(state: SWEState) -> dict[str, Any]:
    return {
        "iteration": state["iteration"] + 1
    }

def repo_index_node(state: SWEState):
    state.repo_files = repo.list_files()
    return state

def file_selector_node(state: SWEState):
    query_vector = embedder.embed(state.issue)

    results = qdrant.search(query_vector, limit=5)

    return {
        **state.model_dump(),
        "selected_files": [r.payload["file_path"] for r in results],
        "qdrant_results": [r.payload for r in results],
    }

def function_selector_node(state):
    embedder = embedder
    qdrant = qdrant

    query_vec = embedder.embed(state.issue)

    results = qdrant.search(query_vec, limit=10)

    state.qdrant_hits = [r.payload for r in results]

    state.selected_functions = [
        {
            "file": r.payload["file_path"],
            "function": r.payload["function_name"]
        }
        for r in results
    ]

    return state

# --------------------
# ROUTER
# --------------------

def route(state: SWEState) -> str:
    if state["tests_passed"]:
        return END

    if state["iteration"] >= state["max_iterations"]:
        return END

    return "coder"




# --------------------
# GRAPH
# --------------------

graph = StateGraph(SWEState)

graph.add_node("load_context", load_context)
graph.add_node("planner", planner_node)
graph.add_node("coder", coder_node)
graph.add_node("apply_patch", apply_patch_node)
graph.add_node("test", test_node)
graph.add_node("review", reviewer_node)
graph.add_node("increment", increment)

graph.set_entry_point("load_context")

graph.add_edge("load_context", "planner")
graph.add_edge("planner", "coder")
graph.add_edge("coder", "apply_patch")
graph.add_edge("apply_patch", "test")
graph.add_edge("test", "review")
graph.add_edge("review", "increment")

graph.add_conditional_edges(
    "increment",
    route,
    {
        "coder": "coder",
        END: END,
    },
)

app = graph.compile()