from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    llm_provider: str = "ollama"
   
    gemini_api_key: str = ""
    gemini_model: str = ""

    nvdia_api_key: str = ""
    nvidia_model: str = ""
    nvdia_url: str = ""
    
    planner_provider: str = ""
    coder_provider: str = ""
    reviewer_provider: str = ""

    default_provider: str = "ollama"

    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5-coder:1.5b"

    qdrant_url: str = ""
    qdrant_api_key: str = ""
    qdrant_collection: str = "swe_agent"

    embedding_provider: str = "ollama"
    embedding_model: str = "nomic-embed-text:latest"

    repo_root: str = "."
    max_context_files: int = 20
    max_iterations: int = 10


    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()