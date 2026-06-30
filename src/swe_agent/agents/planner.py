import json
import re
from typing import Dict, Any

from src.swe_agent.core.state import SWEState
from src.swe_agent.services.indexing_service import IndexingService
from swe_agent.services.llm_factory import get_llm


# =========================================================
# SYSTEM PROMPT (STRICT STRUCTURE OUTPUT)
# =========================================================
SYSTEM_PROMPT = """
You are a senior software architect inside an autonomous SWE-agent.

You MUST return ONLY valid JSON. No markdown, no explanation.

JSON schema:
{
  "root_cause": "string",
  "files_to_modify": ["file1", "file2"],
  "fix_strategy": ["step1", "step2", "step3"]
}

Rules:
- Use ONLY provided repository context
- NEVER invent files
- Prefer minimal safe fixes
- If unsure, return empty arrays instead of guessing
"""


# =========================================================
# MAIN ENTRY
# =========================================================
def run_planner(state: SWEState, context: str,) -> Dict[str, Any]:
    """
    Converts user issue + indexed repo context into a structured plan.
    """

    llm = get_llm(state["planner_provider"])
    # indexer = IndexingService()

    # -----------------------------------------------------
    # 1. Build smart context (RAG via IndexingService)
    # -----------------------------------------------------
    # relevant_context = indexer.build_context(
    #     query=state.get("issue", ""),
    #     repo_files=state.get("repo_files", []),
    #     limit=10,
    # )

    # -----------------------------------------------------
    # 2. Call LLM
    # -----------------------------------------------------
    response = llm.chat(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": build_prompt(state, context),
            },
        ],
    )

    # -----------------------------------------------------
    # 3. Extract text safely
    # -----------------------------------------------------
    text = extract_text(response)

    # -----------------------------------------------------
    # 4. Parse structured output (robust)
    # -----------------------------------------------------
    return parse_planner_output(text)


# =========================================================
# PROMPT BUILDER
# =========================================================
def build_prompt(state: SWEState, context: str) -> str:
    return f"""
ISSUE:
{state.get("issue", "")}

FAILING_TESTS:
{state.get("failing_tests", "")}

RELEVANT_REPOSITORY_CONTEXT (Indexed):
{context}
"""


# =========================================================
# SAFE RESPONSE EXTRACTION
# =========================================================
def extract_text(response: Any) -> str:
    """
    Normalizes LLM response into plain text.
    """
    if hasattr(response, "choices"):
        return response.choices[0].message.content

    if isinstance(response, dict):
        return json.dumps(response)

    return str(response)


# =========================================================
# ROBUST PARSER
# =========================================================
def parse_planner_output(text: str) -> Dict[str, Any]:
    """
    Converts LLM output into strict JSON plan.
    Never crashes pipeline.
    """

    if not text:
        return fallback_plan()

    # 1. Try direct JSON parse
    try:
        return json.loads(text)
    except Exception:
        pass

    # 2. Try extract JSON block
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass

    # 3. Fallback safety plan
    return fallback_plan()


# =========================================================
# FALLBACK PLAN (CRITICAL SAFETY NET)
# =========================================================
def fallback_plan() -> Dict[str, Any]:
    """
    Ensures pipeline NEVER stops even if LLM fails.
    """

    return {
        "root_cause": "planner_llm_failed_or_unparseable_output",
        "files_to_modify": [],
        "fix_strategy": [
            "inspect indexed repository context",
            "identify relevant module",
            "apply minimal safe fix",
            "re-run tests"
        ],
        "fallback": True,
    }