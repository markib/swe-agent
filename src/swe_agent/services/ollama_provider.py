from typing import cast
import requests

from src.swe_agent.config.config import settings
from swe_agent.services.llm_providers import LLMProvider


class OllamaProvider(LLMProvider):
    def chat(self, messages: list[dict[str, str]]) -> str:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": settings.ollama_model,
                "messages": messages,
                "stream": False,
            },
            timeout=120,
        )

        response.raise_for_status()

        return cast(str, response.json()["message"]["content"])