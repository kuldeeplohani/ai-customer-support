from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from pydantic_ai.providers.openai import OpenAIProvider

load_dotenv()


class Settings(BaseSettings):
    google_client_id: str
    google_client_secret: str
    google_refresh_token: str
    database_url: str

    openai_base_url: str
    openai_api_key: str

    classifier_model: str = "openai:openai/gpt-oss-20b"
    agent_model: str = "openai:openai/gpt-oss-20b"

    poll_interval_seconds: int = 60
    dashboard_username: str = "admin"
    dashboard_password: str = ""


settings = Settings()

groq_provider = OpenAIProvider(
    base_url=settings.openai_base_url,
    api_key=settings.openai_api_key,
)