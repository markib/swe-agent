from src.swe_agent.core.state import SWEState
from swe_agent.services.llm_factory import get_llm


def generate_patch(state: SWEState) -> str:
    coder_llm = get_llm(state["coder_provider"])

    response = coder_llm.chat(
        messages=[
            {
                "role": "system",
                "content": """
You are a senior software engineer.

CRITICAL RULES:
- Fix the bug using ONLY provided repo context
- Satisfy failing tests
- Return ONLY a unified diff
- Do NOT invent files
""",
            },
            {
                "role": "user",
                "content": f"""
ISSUE:
{state.get("issue", "")}

FAILING TESTS:
{state.get("failing_tests", "")}

PLAN:
{state.get("plan", "")}

FILES:
{state.get("selected_files", [])}

FUNCTIONS:
{state.get("selected_functions", [])}

CONTEXT:
{state.get("qdrant_hits", [])}
"""
        }
    ])

    # -------------------------
    # SAFE NORMALIZATION
    # -------------------------
    if hasattr(response, "choices"):
        return str(response.choices[0].message.content)

    return str(response)