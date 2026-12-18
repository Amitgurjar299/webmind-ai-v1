"""
Webpage processing service.

Orchestrates:
  load → clean → split → embed → store
"""

import logging
from typing import Any

from app.config.settings import get_settings
from app.database.vector_store import (
    delete_chunks_for_page,
    insert_chunks,
    count_chunks_for_page,
)
from app.rag.document_loader import load_webpage, DocumentLoadError
from app.rag.text_cleaner import clean_text
from app.rag.text_splitter import split_text
from app.rag.embeddings import embed_documents

logger = logging.getLogger(__name__)
settings = get_settings()


def process_webpage(page_id: int, url: str) -> dict[str, Any]:
    """
    Full processing pipeline for a single webpage.

    Returns:
        {
            "pageId": int,
            "status": "READY" | "FAILED",
            "title": str,
            "chunkCount": int,
            "error": str | None
        }
    """
    logger.info("Processing webpage: page_id=%d url=%s", page_id, url)

    # ---- Step 1: Load ----
    try:
        doc = load_webpage(url)
    except DocumentLoadError as exc:
        logger.error("Document load failed for page_id=%d: %s", page_id, exc)
        return _fail_result(page_id, str(exc))
    except Exception as exc:
        logger.error("Unexpected load error for page_id=%d: %s", page_id, exc, exc_info=True)
        return _fail_result(page_id, "Unexpected error loading page")

    # ---- Step 2: Clean ----
    cleaned = clean_text(doc.raw_text)
    if not cleaned or len(cleaned.strip()) < 50:
        return _fail_result(page_id, "No usable content after cleaning")

    # ---- Step 3: Split ----
    chunks = split_text(cleaned)
    if not chunks:
        return _fail_result(page_id, "Text could not be split into chunks")

    logger.info("Split into %d chunks for page_id=%d", len(chunks), page_id)

    # ---- Step 4: Embed ----
    try:
        vectors = embed_documents(chunks)
    except Exception as exc:
        logger.error("Embedding failed for page_id=%d: %s", page_id, exc, exc_info=True)
        return _fail_result(page_id, f"Embedding generation failed: {exc}")

    if len(vectors) != len(chunks):
        return _fail_result(page_id, "Embedding count mismatch")

    # ---- Step 5: Store ----
    try:
        # Remove any previous chunks for this page
        delete_chunks_for_page(page_id)

        chunks_with_embeddings = [
            {
                "chunk_index": i,
                "content": chunk,
                "embedding": vectors[i],
                "metadata": None,
            }
            for i, chunk in enumerate(chunks)
        ]
        insert_chunks(page_id, chunks_with_embeddings)
        stored_count = count_chunks_for_page(page_id)
    except Exception as exc:
        logger.error("Storage failed for page_id=%d: %s", page_id, exc, exc_info=True)
        return _fail_result(page_id, f"Database storage failed: {exc}")

    logger.info(
        "Webpage processing complete: page_id=%d, chunks=%d, title=%r",
        page_id, stored_count, doc.title,
    )

    return {
        "pageId": page_id,
        "status": "READY",
        "title": doc.title,
        "chunkCount": stored_count,
        "contentHash": doc.content_hash,
        "error": None,
    }


def _fail_result(page_id: int, error: str) -> dict[str, Any]:
    return {
        "pageId": page_id,
        "status": "FAILED",
        "title": "",
        "chunkCount": 0,
        "contentHash": None,
        "error": error,
    }
