from src.swe_agent.core.state import SWEState
from swe_agent.services.llm_factory import get_llm


def run_planner(state: SWEState) -> str:
    planner_llm = get_llm(state["planner_provider"])

    response = planner_llm.chat(
        messages=[
            {
                "role": "system",
                "content": """
You are a senior software architect inside an autonomous SWE-agent.

CRITICAL RULES:
- Analyze ONLY the provided repository context.
- NEVER invent files that do not exist.
- NEVER change programming languages.
- ONLY modify files found in CONTEXT.
- Prioritize fixing failing tests.
- If no failing tests exist, generate a development plan.
- Keep recommendations practical and minimal.

Return EXACTLY:

ROOT_CAUSE:
...

FILES_TO_MODIFY:
- file1
- file2

FIX_STRATEGY:
1. ...
2. ...
3. ...
""",
            },
            {
                "role": "user",
                "content": f"""
ISSUE:
{state.get("issue", "")}

FAILING_TESTS:
{state.get("failing_tests", "")}

REPOSITORY_CONTEXT:
{state.get("context", "")}
""",
            },
        ],
    )

    if hasattr(response, "choices"):
        return str(response.choices[0].message.content)

    return str(response)