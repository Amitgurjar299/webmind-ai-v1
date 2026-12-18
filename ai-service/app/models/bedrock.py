"""
AWS Bedrock LLM client via LangChain.
"""

import logging
from functools import lru_cache

import boto3
from langchain_aws import ChatBedrockConverse

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


def _build_boto3_session():
    kwargs = {"region_name": settings.aws_region}
    if settings.aws_access_key_id:
        kwargs["aws_access_key_id"] = settings.aws_access_key_id
    if settings.aws_secret_access_key:
        kwargs["aws_secret_access_key"] = settings.aws_secret_access_key
    if settings.aws_session_token:
        kwargs["aws_session_token"] = settings.aws_session_token
    return boto3.Session(**kwargs)


@lru_cache(maxsize=1)
def get_llm() -> ChatBedrockConverse:
    """Lazily create and cache the Claude LLM instance."""
    session = _build_boto3_session()
    client = session.client("bedrock-runtime")

    logger.info(
        "Initialising ChatBedrock: model=%s region=%s",
        settings.bedrock_model_id, settings.aws_region,
    )

    return ChatBedrockConverse(
    client=client,
    model_id=settings.bedrock_model_id,
    temperature=0.1,
    max_tokens=2048,
    )
