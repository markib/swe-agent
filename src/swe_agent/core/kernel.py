from typing import Optional

from src.swe_agent.core.runtime import RuntimeContext
from src.swe_agent.retrieval.container import Container
from src.swe_agent.services.repo_service import RepoService


class SWEKernel:
    """
    Central dependency container for the SWE-Agent.

    Creates long-lived services once and shares them
    across all graph nodes.

    Services:
    - Repository access
    - Embedding provider
    - Vector database
    """

    def __init__(self) -> None:
        container = Container()

        self.runtime = RuntimeContext(
            repo=RepoService(),
            embedder=container.embedder,
            qdrant=container.qdrant,
        )


# =========================================================
# GLOBAL KERNEL SINGLETON
# =========================================================

_KERNEL: Optional[SWEKernel] = None


def get_kernel() -> SWEKernel:
    """
    Returns singleton kernel instance.

    Creates kernel only once for the entire
    SWE-Agent lifecycle.
    """
    global _KERNEL

    if _KERNEL is None:
        _KERNEL = SWEKernel()

    return _KERNEL


def get_runtime() -> RuntimeContext:
    """
    Convenience helper used by graph nodes.

    Example:
        runtime = get_runtime()

        files = runtime.repo.list_files()
    """
    return get_kernel().runtime


def reset_kernel() -> None:
    """
    Useful for unit tests.

    Forces recreation of runtime/services.
    """
    global _KERNEL
    _KERNEL = None