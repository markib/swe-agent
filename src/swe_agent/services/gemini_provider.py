from google import genai

from src.swe_agent.config.config import settings
from swe_agent.services.llm_providers import LLMProvider


class GeminiProvider(LLMProvider):
    def __init__(self) -> None:
        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )

    def chat(self, messages: list[dict[str, str]]) -> str:
        prompt = "\n".join(
            f"{m['role']}: {m['content']}"
            for m in messages
        )

        response = self.client.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
        )

        return response.text or ""