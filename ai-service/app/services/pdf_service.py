"""PDF processing service using the existing WebMind RAG pipeline."""

import hashlib
import json
import logging
from pathlib import Path
from typing import Any

from pypdf import PdfReader

from app.rag.text_cleaner import clean_text
from app.rag.text_splitter import split_text
from app.rag.embeddings import embed_documents
from app.database.vector_store import delete_chunks_for_page, insert_chunks, count_chunks_for_page

logger = logging.getLogger(__name__)


def process_pdf(page_id: int, file_path: str, original_filename: str) -> dict[str, Any]:
    logger.info("Processing PDF: page_id=%d file=%s", page_id, original_filename)
    path = Path(file_path)
    if not path.exists():
        return _fail(page_id, "Uploaded PDF file is not available to the AI service.")
    if path.stat().st_size == 0:
        return _fail(page_id, "The uploaded PDF file is empty.")

    try:
        reader = PdfReader(str(path))
        pages = []
        for number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append((number, text))
    except Exception as exc:
        logger.error("PDF extraction failed: %s", exc, exc_info=True)
        return _fail(page_id, f"PDF extraction failed: {exc}")

    if not pages:
        return _fail(page_id, "No extractable text was found in the PDF. It may be scanned or image-only.")

    chunks = []
    for page_number, page_text in pages:
        cleaned = clean_text(page_text)
        if not cleaned:
            continue
        for chunk in split_text(cleaned):
            chunks.append((page_number, chunk))

    if not chunks:
        return _fail(page_id, "No usable text was found in the PDF after cleaning and chunking.")

    texts = [chunk for _, chunk in chunks]
    try:
        vectors = embed_documents(texts)
    except Exception as exc:
        logger.error("PDF embedding failed for page_id=%d: %s", page_id, exc, exc_info=True)
        return _fail(page_id, f"Embedding generation failed: {exc}")

    if len(vectors) != len(texts):
        return _fail(page_id, "Embedding count mismatch while processing the PDF.")

    try:
        delete_chunks_for_page(page_id)
        content_hash = hashlib.sha256("\n".join(texts).encode("utf-8")).hexdigest()
        rows = []
        for i, ((page_number, chunk), vector) in enumerate(zip(chunks, vectors)):
            rows.append({
                "chunk_index": i,
                "content": chunk,
                "embedding": vector,
                "metadata": json.dumps({
                    "source_type": "pdf",
                    "page": page_number,
                    "filename": original_filename,
                }),
            })
        insert_chunks(page_id, rows)
        count = count_chunks_for_page(page_id)
    except Exception as exc:
        logger.error("PDF storage failed for page_id=%d: %s", page_id, exc, exc_info=True)
        return _fail(page_id, f"Database storage failed: {exc}")

    try:
        path.unlink()
    except OSError:
        logger.warning("Could not remove processed PDF: %s", path)

    logger.info("PDF processing complete: page_id=%d chunks=%d pages=%d", page_id, count, len(pages))
    return {
        "pageId": page_id,
        "status": "READY",
        "title": original_filename,
        "chunkCount": count,
        "contentHash": content_hash,
        "error": None,
    }


def _fail(page_id: int, error: str) -> dict[str, Any]:
    return {
        "pageId": page_id,
        "status": "FAILED",
        "title": "",
        "chunkCount": 0,
        "contentHash": None,
        "error": error,
    }
