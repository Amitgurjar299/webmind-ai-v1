"""
Vector similarity retrieval from pgvector.
"""

import logging
from typing import Any

from app.config.settings import get_settings
from app.database.vector_store import similarity_search
from app.rag.embeddings import embed_text

logger = logging.getLogger(__name__)
settings = get_settings()


def retrieve_relevant_chunks(
    page_id: int,
    question: str,
    top_k: int | None = None,
) -> list[dict[str, Any]]:
    """
    Embed the question, run a cosine similarity search against
    the page's stored chunk embeddings, and return the top-k results.

    Returns:
        List of dicts: { id, chunk_index, content, similarity }
    """
    if top_k is None:
        top_k = settings.top_k

    logger.info("Retrieving chunks: page_id=%d, top_k=%d", page_id, top_k)

    # Embed the question
    query_vector = embed_text(question)

    # Search pgvector
    chunks = similarity_search(
        page_id=page_id,
        query_embedding=query_vector,
        top_k=top_k,
    )

    logger.info(
        "Retrieved %d chunks for page_id=%d (question len=%d)",
        len(chunks), page_id, len(question),
    )
    return chunks
