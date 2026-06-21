from swe_agent.services.retrieval_service import (
    RetrievalService,
)


def build_context(state):

    retrieval = RetrievalService()

    results = retrieval.retrieve_functions(
        state.issue
    )

    blocks = []

    for hit in results:

        payload = hit.payload

        blocks.append(
            f"""
FILE: {payload['file_path']}

FUNCTION:
{payload['function_name']}

CODE:
{payload['source']}
"""
        )

    state.context = "\n\n".join(blocks)

    return state