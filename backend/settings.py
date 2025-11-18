"""Application settings loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""

    # Ollama Configuration
    ollama_host: str = "http://localhost:11434"
    model_name: str = "codellama:7b"
    llm_timeout: int = 30

    # Code Execution Configuration
    code_timeout: int = 5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


# Global settings instance
settings = Settings()
