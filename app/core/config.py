from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Application
    app_name: str = "edupath"
    app_version: str = "1.0.0"
    environment: str = "development"
    debug: bool = False
    log_level: str = "INFO"

    # AWS
    aws_region: str = "us-east-1"
    aws_account_id: str = ""
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_endpoint_url: str = ""  # LocalStack override

    # DynamoDB
    dynamodb_courses_table: str = "edupath-dev-courses"
    dynamodb_learners_table: str = "edupath-dev-learners"
    dynamodb_quizzes_table: str = "edupath-dev-quizzes"
    dynamodb_plans_table: str = "edupath-dev-plans"

    # S3
    s3_pdfs_bucket: str = "edupath-dev-pdfs"
    s3_indexes_bucket: str = "edupath-dev-indexes"

    # SQS
    sqs_ingestion_queue_url: str = ""
    sqs_ingestion_dlq_url: str = ""

    # Bedrock (Claude Haiku)
    bedrock_model_id: str = "us.anthropic.claude-haiku-4-5-20251001-v1:0"
    bedrock_region: str = "us-east-1"

    # Cognito
    cognito_user_pool_id: str = ""
    cognito_client_id: str = ""
    cognito_region: str = "us-east-1"

    # HuggingFace
    hf_quiz_model: str = "valhalla/t5-small-qa-qg-hl"
    hf_summarizer_model: str = "facebook/bart-large-cnn"
    hf_embedder_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    hf_cache_dir: str = ".cache/huggingface"

    # Rate Limiting
    rate_limit_ask_per_day: int = 20
    rate_limit_requests_per_minute: int = 60

    # CORS
    cors_origins: list[str] = ["http://localhost:3000"]

    @property
    def is_development(self) -> bool:
        return self.environment in ("development", "test")

    @property
    def boto3_kwargs(self) -> dict:
        kwargs: dict = {"region_name": self.aws_region}
        if self.aws_endpoint_url:
            kwargs["endpoint_url"] = self.aws_endpoint_url
        return kwargs


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
