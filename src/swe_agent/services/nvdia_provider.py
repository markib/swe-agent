import requests
from src.swe_agent.config.config import settings
from swe_agent.services.llm_providers import LLMProvider


class NvdiaProvider(LLMProvider):
    def __init__(self) -> None:
        self.url = settings.nvdia_url
        self.headers = {
            "Authorization": f"Bearer {settings.nvdia_api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        self.model_name = settings.nvidia_model

    def chat(self, messages: list[dict[str, str]]) -> str:
        """
        Dispatches chat messages directly to NVIDIA's OpenAI-compatible endpoint
        via standard HTTP POST.
        """
        payload = {
            "model": self.model_name,
            # Pass the list of message dicts [{"role": "...", "content": "..."}] directly
            "messages": messages,
            "max_tokens": 8192,
            "temperature": 1.00,
            "top_p": 0.95,
            "stream": False
        }

        try:
            response = requests.post(
                self.url, 
                headers=self.headers, 
                json=payload, 
                timeout=30  # Good practice to add a timeout for network calls
            )
            
            # Raise an exception for 4xx or 5xx status codes
            response.raise_for_status()
            
            response_data = response.json()
            
            # Safely extract the content text string from the standard OpenAI payload structure
            return response_data["choices"][0]["message"]["content"] or ""
            
        except Exception as e:
            # Return or handle error strings safely within your agent workflow
            return f"Error executing NvdiaProvider via HTTP client: {e}"