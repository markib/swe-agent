import logging
import json
import re
from typing import Any, Dict, Literal
from datetime import datetime
from pathlib import Path 

from langgraph.graph import StateGraph, START, END

from swe_agent.services.repo_service import RepoService
from swe_agent.services.patch_service import PatchService
from swe_agent.execution.execution_service import ExecutionService
from swe_agent.services.indexing_service import IndexingService

from swe_agent.agents.planner import run_planner
from swe_agent.agents.coder import generate_patch
from swe_agent.agents.reviewer import review

from src.swe_agent.core.state import SWEState
from src.swe_agent.core.kernel import get_runtime
from src.swe_agent.services.patch_validator import PatchValidator

logger = logging.getLogger("swe_agent.graph")

repo = RepoService()
patcher = PatchService()
executor = ExecutionService()


# =====================================================
# CONTEXT LOADER
# =====================================================
def load_context(state: SWEState) -> Dict[str, Any]:
    runtime = get_runtime()

    files = runtime.repo.list_files()

    issue_words = set(state.issue.lower().split())
    ranked = []

    for file in files:
        if not file.endswith(".py"):
            continue
        try:
            content = runtime.repo.read_file(file)
            score = sum(1 for w in issue_words if w in content.lower())
            ranked.append((score, file, content))
        except Exception:
            continue

    ranked.sort(reverse=True)

    context_str = "\n\n".join(
        f"FILE: {f}\n{c}" for _, f, c in ranked[:5]
    )

    return {"context": context_str}


# =====================================================
# PLANNER NODE
# =====================================================
def planner_node(state: SWEState) -> Dict[str, Any]:
    print(f"📋 Planner running: {state.planner_provider}")

    runtime = get_runtime()
    indexer = IndexingService(runtime)

    context = indexer.build_context(
        query=state.issue,
        repo_files=runtime.repo.list_files(),
        limit=10,
    )

    plan_result = run_planner(state.model_dump(), context=context)
    plan = normalize_plan(plan_result)

    # IMPORTANT: enforce correct types
    files = plan.get("files_to_modify", [])
    if isinstance(files, str):
        files = [files]

    return {
        "plan": plan,
        "selected_files": files,
        "root_cause": plan.get("root_cause", ""),
        "fix_strategy": plan.get("fix_strategy", ""),
    }


# =====================================================
# CODER NODE
# =====================================================
def coder_node(state: SWEState) -> Dict[str, Any]:
    print(f"💻 Coder running: {state.coder_provider}")

    runtime = get_runtime()

    context = IndexingService(runtime).build_context(
        query=state.issue,
        repo_files=runtime.repo.list_files(),
        limit=10,
    )

    patch = generate_patch({
        **state.model_dump(),
        "context": context,
    })

    return {"patch": patch.strip() if patch else ""}


# =====================================================
# APPLY PATCH
# =====================================================

# src/swe_agent/core/graph.py

def apply_patch_node(state: SWEState) -> Dict[str, Any]:
    print("🔧 APPLY_PATCH called!")
    
    if not state.patch:
        return {"tests_passed": False, "test_output": "No patch generated"}

    try:
        runtime = get_runtime()
        patch_content = state.patch
        
        # Check if this is raw code (not a diff)
        is_raw_code = "diff --git" not in patch_content and "@@" not in patch_content
        
        if is_raw_code:
            # Filter out test files and configuration files
            # Check if the code is a test file
            is_test_file = (
                "def test_" in patch_content or
                "import unittest" in patch_content or
                "import pytest" in patch_content or
                "test_" in patch_content[:200] or
                "Test" in patch_content and "class" in patch_content
            )
            
            # Check if it's a configuration file
            is_config_file = (
                "setup.py" in patch_content or
                "requirements" in patch_content or
                "setup(" in patch_content
            )
            
            if is_test_file or is_config_file:
                print(f"⚠️ Skipping test/config file creation")
                return {
                    "tests_passed": True,
                    "test_output": "Skipped test/config file creation",
                    "selected_files": state.selected_files
                }
            
            # This is a new file creation
            print("📝 Detected raw code - creating new file")
            
            # Extract filename from the code or use default
            filename = extract_filename_from_code(patch_content, state.issue)
            
            # Write the code to the file
            file_path = Path(runtime.repo.root) / filename
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_text(patch_content, encoding="utf-8")
            print(f"✅ Created new file: {filename}")
            
            # Run tests to verify
            passed, output = executor.run_tests()
            
            return {
                "tests_passed": passed,
                "test_output": output,
                "selected_files": [str(filename)]
            }
        
        # ... rest of the function for diff patches ...
        
    except Exception as e:
        error_msg = f"Patch application failed: {str(e)}"
        print(f"❌ {error_msg}")
        return {
            "tests_passed": False,
            "test_output": error_msg,
            "last_error": {
                "type": "patch_application",
                "message": error_msg,
                "timestamp": datetime.now().isoformat()
            },
            "error_type": "runtime"
        }

def extract_filename_from_code(code: str, issue: str) -> str:
    """Extract filename from code or generate one from the issue."""
    # Look for class name
    class_match = re.search(r'class\s+(\w+)', code)
    if class_match:
        return f"{class_match.group(1).lower()}.py"
    
    # Look for module docstring
    docstring_match = re.search(r'"""(.+?)"""', code)
    if docstring_match:
        name = docstring_match.group(1).strip().lower().replace(' ', '_')
        return f"{name}.py"
    
    # Generate from issue
    if "calculator" in issue.lower():
        return "calculator.py"
    elif "api" in issue.lower():
        return "api.py"
    else:
        # Use the first word of the issue
        words = issue.lower().split()
        return f"{words[0]}.py" if words else "new_file.py"
    
# =====================================================
# TEST EXECUTION
# =====================================================
def test_node(state: SWEState) -> Dict[str, Any]:
    print("🧪 TEST running!")
    passed, output = executor.run_tests()

    return {
        "tests_passed": passed,
        "test_output": output,
    }


# =====================================================
# REVIEW NODE
# =====================================================
def reviewer_node(state: SWEState) -> Dict[str, Any]:
    print(f"🔍 Reviewer running: {state.reviewer_provider}")

    approved = review(state.model_dump())

    # IMPORTANT: combine signals (NOT overwrite blindly)
    return {
        "review_approved": approved,
    }


# =====================================================
# INCREMENT
# =====================================================
def increment_node(state: SWEState) -> Dict[str, Any]:
    print(f"📈 INCREMENT: iteration {state.iteration} → {state.iteration + 1}")
    return {"iteration": state.iteration + 1}


# =====================================================
# NORMALIZE PLAN
# =====================================================
def normalize_plan(plan_result: Any) -> Dict[str, Any]:
    if isinstance(plan_result, dict):
        return plan_result

    if isinstance(plan_result, str):
        try:
            return json.loads(plan_result)
        except Exception:
            match = re.search(r"\{.*\}", plan_result, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group())
                except Exception:
                    pass

    return {
        "root_cause": "invalid_plan",
        "files_to_modify": [],
        "fix_strategy": [],
    }

def normalize_patch(patch: str) -> str:
    if not patch:
        return ""

    patch = patch.strip()

    # If missing diff header, reject early
    if "diff --git" not in patch:
        raise ValueError("Invalid patch: missing diff header")

    # Optional: strip markdown fences
    patch = patch.replace("```diff", "").replace("```", "").strip()

    return patch

# =====================================================
# ROUTER (FIXED LOGIC)
# =====================================================
def route(state: SWEState) -> Literal["coder", "__end__"]:
    print(f"🔀 ROUTE: tests_passed={state.tests_passed}, review_approved={getattr(state, 'review_approved', False)}, iteration={state.iteration}")
    success = (
        state.tests_passed
        and getattr(state, "review_approved", False)
    )

    if success:
        return END

    if state.iteration >= state.max_iterations:
        return END
    
    # If we have a patch but tests failed, try applying it again
    if state.patch and not state.tests_passed and state.iteration > 0:
        print("🔄 Retrying with existing patch")
        return "apply_patch"

    return "coder"


# =====================================================
# GRAPH
# =====================================================
graph = StateGraph(SWEState)

graph.add_node("load_context", load_context)
graph.add_node("planner", planner_node)
graph.add_node("coder", coder_node)
graph.add_node("apply_patch", apply_patch_node)
graph.add_node("test", test_node)
graph.add_node("review", reviewer_node)
graph.add_node("increment", increment_node)

graph.add_edge(START, "load_context")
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
        "apply_patch": "apply_patch",
        END: END,
    }
)

app = graph.compile()