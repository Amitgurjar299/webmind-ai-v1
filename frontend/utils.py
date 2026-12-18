"""Pure utility functions - no Streamlit imports."""

import re
import hashlib
from urllib.parse import urlparse
from typing import Optional


def is_valid_url(url: str) -> bool:
    """Return True if the string is a valid http/https URL."""
    url = url.strip()
    if not url:
        return False
    try:
        result = urlparse(url)
        return result.scheme in ("http", "https") and bool(result.netloc)
    except Exception:
        return False


def normalise_url(url: str) -> str:
    """Strip whitespace; add https:// if scheme is missing."""
    url = url.strip()
    if url and not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def truncate(text: str, max_length: int = 80, suffix: str = "…") -> str:
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def extract_domain(url: str) -> str:
    try:
        return urlparse(url).netloc or url
    except Exception:
        return url


def format_page_title(title: Optional[str], url: str) -> str:
    if title and title.strip():
        return truncate(title.strip(), 80)
    return extract_domain(url)


def format_sources(sources) -> list:
    """Normalise source objects to plain strings."""
    formatted = []
    if not sources:
        return formatted
    for src in sources:
        if isinstance(src, str):
            formatted.append(src.strip())
        elif isinstance(src, dict):
            text = (
                src.get("content")
                or src.get("text")
                or src.get("chunk")
                or str(src)
            )
            formatted.append(text.strip())
        else:
            formatted.append(str(src).strip())
    return [s for s in formatted if s]


def format_source_objects(sources) -> list:
    """Return source dicts with chunkId and content."""
    result = []
    if not sources:
        return result
    for src in sources:
        if isinstance(src, dict):
            result.append({
                "chunkId": src.get("chunkId", src.get("chunk_id", "")),
                "content": src.get("content", src.get("text", str(src))),
            })
        else:
            result.append({"chunkId": "", "content": str(src)})
    return result


def validate_password(password: str) -> Optional[str]:
    if len(password) < 8:
        return "Password must be at least 8 characters."
    if not re.search(r"[A-Z]", password):
        return "Password must contain at least one uppercase letter."
    if not re.search(r"[0-9]", password):
        return "Password must contain at least one number."
    return None


def role_avatar(role: str) -> str:
    return {"user": "🧑", "assistant": "🤖"}.get(role, "💬")
