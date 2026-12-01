from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    database_url: str = "sqlite:///./workflow.db"
    llm_base_url: str = "https://api.groq.com/openai/v1"
    groq_api_key: str = ""
    llm_model: str = "openai/gpt-oss-20b"
    workspace_root: str = "./generated"
    max_workflow_iterations: int = 3
    max_generated_files: int = 40
    max_file_bytes: int = 200_000
    cors_origins: list[str] = ["http://localhost:5173"]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
