from swe_agent.services.llm_factory import get_llm


def decompose(state):
    llm = get_llm(state.planner_provider)

    res = llm.chat(messages=[
        {"role": "system", "content": "Break task into atomic coding steps."},
        {"role": "user", "content": state.issue}
    ])

    return {
        "subtasks": res
    }