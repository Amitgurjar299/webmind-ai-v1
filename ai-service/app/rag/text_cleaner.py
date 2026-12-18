"""
Text cleaning pipeline.

Removes noise from extracted webpage text:
- Excessive whitespace
- Repeated characters
- Very short lines
- Common boilerplate patterns
"""

import re
import logging

logger = logging.getLogger(__name__)


def clean_text(raw_text: str) -> str:
    """
    Apply a series of cleaning operations to raw extracted text.
    Returns cleaned text suitable for chunking and embedding.
    """
    if not raw_text:
        return ""

    text = raw_text

    # Normalise line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove null bytes and other control characters (except newlines and tabs)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", text)

    # Remove URLs (keep surrounding context)
    text = re.sub(r"https?://\S+", "[URL]", text)

    # Remove email addresses
    text = re.sub(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "[EMAIL]", text)

    # Collapse runs of the same character (e.g., "------" → "—")
    text = re.sub(r"-{3,}", "—", text)
    text = re.sub(r"={3,}", "═", text)
    text = re.sub(r"\.{4,}", "…", text)

    # Remove lines that are just punctuation / symbols
    lines = text.split("\n")
    cleaned_lines = []
    for line in lines:
        stripped = line.strip()
        # Keep lines with at least 3 word characters
        if len(re.findall(r"\w", stripped)) >= 3:
            cleaned_lines.append(stripped)

    text = "\n".join(cleaned_lines)

    # Collapse multiple blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Collapse multiple spaces
    text = re.sub(r" {2,}", " ", text)

    text = text.strip()
    logger.debug("Text cleaned: %d → %d characters", len(raw_text), len(text))
    return text
