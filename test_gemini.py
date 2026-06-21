from google import genai
from swe_agent.config.config import settings

client = genai.Client(
    api_key=settings.gemini_api_key
)

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="Say hello"
)

print(response.text)