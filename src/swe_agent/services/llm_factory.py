
from typing import Optional
from .llm_providers import LLMProvider
from .gemini_provider import GeminiProvider
from .ollama_provider import OllamaProvider


def get_llm(provider: Optional[str] = None) -> LLMProvider:
    
    if provider == "gemini":
        return GeminiProvider()

    if provider == "ollama":
        return OllamaProvider()

    raise ValueError(f"Unknown LLM provider: {provider}")