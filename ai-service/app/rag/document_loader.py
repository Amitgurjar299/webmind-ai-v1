"""
Webpage loading and raw content extraction.

Handles:
- HTTP fetching with proper headers
- HTML parsing and text extraction
- Title extraction
- Error handling for blocked/unavailable pages
"""

import logging
import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Realistic browser headers to avoid simple bot-blocking
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

_REQUEST_TIMEOUT = 30


@dataclass
class LoadedDocument:
    url: str
    title: str
    raw_text: str
    content_hash: str


class DocumentLoadError(Exception):
    """Raised when a webpage cannot be loaded or has no usable content."""
    pass


def load_webpage(url: str) -> LoadedDocument:
    """
    Fetch a webpage and extract its readable text content.

    Raises DocumentLoadError on any failure.
    """
    _validate_url(url)

    logger.info("Loading webpage: %s", url)

    try:
        response = requests.get(
            url,
            headers=_HEADERS,
            timeout=_REQUEST_TIMEOUT,
            allow_redirects=True,
        )
    except requests.exceptions.ConnectionError as exc:
        raise DocumentLoadError(f"Cannot connect to {url}: {exc}") from exc
    except requests.exceptions.Timeout:
        raise DocumentLoadError(f"Request timed out loading {url}")
    except requests.exceptions.RequestException as exc:
        raise DocumentLoadError(f"Request failed for {url}: {exc}") from exc

    if response.status_code == 403:
        raise DocumentLoadError(f"Access denied (403) for {url}")
    if response.status_code == 404:
        raise DocumentLoadError(f"Page not found (404): {url}")
    if response.status_code == 429:
        raise DocumentLoadError(f"Rate limited (429) by {url}")
    if not response.ok:
        raise DocumentLoadError(
            f"HTTP {response.status_code} loading {url}"
        )

    content_type = response.headers.get("Content-Type", "")
    if "text/html" not in content_type and "application/xhtml" not in content_type:
        # Try to handle plain text responses
        if "text/plain" in content_type:
            raw_text = response.text
        else:
            raise DocumentLoadError(
                f"Unsupported content type '{content_type}' for {url}. "
                "Only HTML and plain text are supported."
            )
    else:
        raw_text = _extract_text_from_html(response.text, url)

    if not raw_text or len(raw_text.strip()) < 50:
        raise DocumentLoadError(
            f"No readable content found at {url}. "
            "The page may require JavaScript or authentication."
        )

    # Enforce max page size
    if len(raw_text) > settings.max_page_size:
        logger.warning(
            "Page too large (%d chars), truncating to %d for %s",
            len(raw_text), settings.max_page_size, url,
        )
        raw_text = raw_text[: settings.max_page_size]

    title = _extract_title(response.text) or _domain_as_title(url)

    # Compute SHA-256 hash
    import hashlib
    content_hash = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()

    logger.info(
        "Loaded page: title=%r, chars=%d, hash=%s", title, len(raw_text), content_hash[:12]
    )

    return LoadedDocument(
        url=url,
        title=title,
        raw_text=raw_text,
        content_hash=content_hash,
    )


# ---------------------------------------------------------------------------
# Private helpers
# ---------------------------------------------------------------------------

def _validate_url(url: str) -> None:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise DocumentLoadError(f"Invalid URL scheme: {url}")
    if not parsed.netloc:
        raise DocumentLoadError(f"Invalid URL (no host): {url}")
    # Block private IP ranges to prevent SSRF
    hostname = parsed.hostname or ""
    _block_private_hosts(hostname)


def _block_private_hosts(hostname: str) -> None:
    """Block requests to localhost, private IPs (basic SSRF protection)."""
    blocked = [
        "localhost", "127.0.0.1", "0.0.0.0", "::1",
        "169.254.", "10.", "192.168.",
    ]
    for blocked_prefix in blocked:
        if hostname == blocked_prefix or hostname.startswith(blocked_prefix):
            raise DocumentLoadError(
                f"Requests to internal hosts are not allowed: {hostname}"
            )



def _extract_text_from_html(html: str, url: str) -> str:
    """Parse HTML and extract readable text, removing boilerplate."""
    try:
        soup = BeautifulSoup(html, "lxml")
    except Exception:
        soup = BeautifulSoup(html, "html.parser")

    # Remove unnecessary HTML elements
    for tag in soup.find_all([
        "script", "style", "noscript", "nav", "footer", "header",
        "aside", "form", "button", "input", "select", "textarea",
        "iframe", "embed", "object", "link", "meta", "svg", "canvas",
        "video", "audio",
    ]):
        tag.decompose()

    # Find possible main-content containers
    candidates = [
        soup.find("article"),
        soup.find("main"),
        soup.find(id="mw-content-text"),
        soup.find(class_="mw-parser-output"),
        soup.find(id=re.compile(r"(content|main|article)", re.I)),
        soup.find(class_=re.compile(
            r"(content|main|article|post|entry)", re.I
        )),
        soup.find("body"),
        soup,
    ]

    # Choose the candidate containing the most text
    texts = []

    for candidate in candidates:
        if candidate is not None:
            text = candidate.get_text(separator=" ", strip=True)
            text = re.sub(r"\s+", " ", text).strip()

            if text:
                texts.append(text)

    raw = max(texts, key=len, default="")

    logger.info(
        "Extracted webpage text: chars=%d url=%s",
        len(raw),
        url
    )

    return raw


def _extract_title(html: str) -> Optional[str]:
    """Extract <title> or first <h1> from HTML."""
    try:
        soup = BeautifulSoup(html, "lxml")
        if soup.title and soup.title.string:
            return soup.title.string.strip()[:500]
        h1 = soup.find("h1")
        if h1:
            return h1.get_text(strip=True)[:500]
    except Exception:
        pass
    return None


def _domain_as_title(url: str) -> str:
    return urlparse(url).netloc or url
