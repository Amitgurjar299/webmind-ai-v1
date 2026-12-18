"""
RAG query service.

Thin wrapper around chain.run_rag that adds
logging, validation, and error handling.
"""

import logging
from typing import Any

from app.database.vector_store import count_chunks_for_page
from app.rag.chain import run_rag

logger = logging.getLogger(__name__)


def query_page(
    page_id: int,
    question: str,
    chat_history: list[dict] | None = None,
) -> dict[str, Any]:
    """
    Query a processed page using RAG.

    Returns:
        {"answer": str, "sources": [{"chunkId": int, "content": str}]}

    Raises:
        ValueError if the page has no chunks stored.
    """
    if not question or not question.strip():
        return {
            "answer": "Please provide a question.",
            "sources": [],
        }

    chunk_count = count_chunks_for_page(page_id)
    if chunk_count == 0:
        raise ValueError(
            f"Page {page_id} has no stored chunks. "
            "Please process the document before querying."
        )

    logger.info(
        "RAG query: page_id=%d, question=%r, history=%d",
        page_id, question[:80], len(chat_history or []),
    )

    result = run_rag(
        page_id=page_id,
        question=question,
        chat_history=chat_history or [],
    )

    return result
