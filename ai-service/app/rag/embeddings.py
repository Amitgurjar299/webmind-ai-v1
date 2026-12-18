"""
AWS Bedrock embedding generation via LangChain.

Wraps BedrockEmbeddings and provides a clean interface
for single-text and batch embedding generation.
"""

import logging
from functools import lru_cache
from typing import Optional

import boto3
from langchain_aws import BedrockEmbeddings

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


def _build_boto3_session():
    """Build a boto3 session from environment credentials."""
    kwargs = {"region_name": settings.aws_region}
    if settings.aws_access_key_id:
        kwargs["aws_access_key_id"] = settings.aws_access_key_id
    if settings.aws_secret_access_key:
        kwargs["aws_secret_access_key"] = settings.aws_secret_access_key
    if settings.aws_session_token:
        kwargs["aws_session_token"] = settings.aws_session_token
    return boto3.Session(**kwargs)


@lru_cache(maxsize=1)
def _get_embeddings_model() -> BedrockEmbeddings:
    """Lazily create and cache the BedrockEmbeddings instance."""
    session = _build_boto3_session()
    client = session.client("bedrock-runtime")
    logger.info(
        "Initialising BedrockEmbeddings: model=%s region=%s",
        settings.bedrock_embedding_model_id, settings.aws_region,
    )
    return BedrockEmbeddings(
        client=client,
        model_id=settings.bedrock_embedding_model_id,
    )


def embed_text(text: str) -> list[float]:
    """
    Generate an embedding vector for a single text string.
    Returns a list of floats.
    """
    if not text or not text.strip():
        raise ValueError("Cannot embed empty text")

    model = _get_embeddings_model()
    vector = model.embed_query(text)
    logger.debug("Generated embedding: dims=%d", len(vector))
    return vector


def embed_documents(texts: list[str]) -> list[list[float]]:
    """
    Generate embeddings for a list of documents.
    Uses LangChain's batch embedding which is more efficient.
    Returns a list of embedding vectors.
    """
    if not texts:
        return []

    # Filter empty texts
    valid_texts = [t.strip() for t in texts if t and t.strip()]
    if not valid_texts:
        return []

    model = _get_embeddings_model()
    vectors = model.embed_documents(valid_texts)
    logger.info("Generated %d embeddings", len(vectors))
    return vectors
