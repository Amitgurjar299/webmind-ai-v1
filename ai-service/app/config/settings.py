"""
Centralised application settings loaded from environment variables.
All configuration lives here — never scattered across source files.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- Database ----
    db_host: str = Field(default="localhost", alias="DB_HOST")
    db_port: int = Field(default=5432, alias="DB_PORT")
    db_name: str = Field(default="webmind", alias="DB_NAME")
    db_user: str = Field(default="webmind", alias="DB_USER")
    db_password: str = Field(default="webmind_secret", alias="DB_PASSWORD")

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    # ---- AWS ----
    aws_region: str = Field(default="us-east-1", alias="AWS_REGION")
    aws_access_key_id: str | None = Field(default=None, alias="AWS_ACCESS_KEY_ID")
    aws_secret_access_key: str | None = Field(default=None, alias="AWS_SECRET_ACCESS_KEY")
    aws_session_token: str | None = Field(default=None, alias="AWS_SESSION_TOKEN")

    # ---- Bedrock Models ----
    bedrock_model_id: str = Field(
        default="anthropic.claude-3-5-sonnet-20241022-v2:0",
        alias="BEDROCK_MODEL_ID",
    )
    bedrock_embedding_model_id: str = Field(
        default="amazon.titan-embed-text-v2:0",
        alias="BEDROCK_EMBEDDING_MODEL_ID",
    )
    bedrock_embedding_dimensions: int = Field(
        default=1024,
        alias="BEDROCK_EMBEDDING_DIMENSIONS",
    )

    # ---- RAG ----
    chunk_size: int = Field(default=1000, alias="CHUNK_SIZE")
    chunk_overlap: int = Field(default=150, alias="CHUNK_OVERLAP")
    top_k: int = Field(default=5, alias="TOP_K")
    max_history_messages: int = Field(default=10, alias="MAX_HISTORY_MESSAGES")

    # ---- Limits ----
    max_page_size: int = Field(default=500_000, alias="MAX_PAGE_SIZE")

    # ---- Kafka ----
    kafka_bootstrap_servers: str = Field(
        default="localhost:9092", alias="KAFKA_BOOTSTRAP_SERVERS"
    )
    kafka_group_id: str = Field(
    default="ai-service-group",
    alias="KAFKA_GROUP_ID"
    )
    kafka_topic_page_processing: str = Field(
        default="page-processing",
        alias="KAFKA_TOPIC_PAGE_PROCESSING"
    )
    kafka_topic_page_status: str = Field(
        default="page-status",
        alias="KAFKA_TOPIC_PAGE_STATUS"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
