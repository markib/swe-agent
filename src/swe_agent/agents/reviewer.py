from src.swe_agent.core.state import SWEState
from swe_agent.services.llm_factory import get_llm


def review(state: SWEState) -> bool:
    reviewer_llm = get_llm(state["reviewer_provider"])

    response = reviewer_llm.chat(
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a strict code reviewer. "
                    "Respond ONLY with APPROVED or REJECTED."
                ),
            },
            {
                "role": "user",
                "content": f"""
CODE:
{state.get("patch", "")}

TEST OUTPUT:
{state.get("test_output", "")}
""",
            },
        ],
    )

    # -------------------------
    # SAFE NORMALIZATION
    # -------------------------
    if hasattr(response, "choices"):
        text = str(response.choices[0].message.content)
    else:
        text = str(response)

    return bool(text.strip().upper() == "APPROVED")