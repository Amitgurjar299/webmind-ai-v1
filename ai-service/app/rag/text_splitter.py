"""
Text chunking using LangChain's RecursiveCharacterTextSplitter.
"""

import logging
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


def split_text(text: str) -> list[str]:
    """
    Split cleaned text into overlapping chunks.

    Uses RecursiveCharacterTextSplitter which tries to split on:
    paragraphs → sentences → words → characters

    Returns a list of non-empty chunk strings.
    """
    if not text or not text.strip():
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", "! ", "? ", ", ", " ", ""],
    )

    chunks = splitter.split_text(text)

    # Filter out empty or very short chunks
    chunks = [c.strip() for c in chunks if c.strip() and len(c.strip()) >= 30]

    logger.info(
        "Split text (%d chars) into %d chunks (size=%d, overlap=%d)",
        len(text), len(chunks), settings.chunk_size, settings.chunk_overlap,
    )
    return chunks
