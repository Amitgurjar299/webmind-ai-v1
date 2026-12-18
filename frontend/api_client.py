"""
HTTP client for the Spring Boot backend.
All backend calls are centralised here.
"""

import os
import requests
from typing import Optional

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8080")

PROCESS_TIMEOUT = 180
CHAT_TIMEOUT = 90
DEFAULT_TIMEOUT = 15


def _headers(token: Optional[str] = None) -> dict:
    h = {"Content-Type": "application/json"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    return h


def _safe(response: requests.Response) -> dict:
    """Convert response to a standard dict."""
    try:
        body = response.json()
    except Exception:
        body = {}
    if response.ok:
        return {"success": True, "data": body, "error": None,
                "status": response.status_code}
    error_msg = (body.get("message") or body.get("error")
                 or f"HTTP {response.status_code}")
    return {"success": False, "data": body, "error": error_msg,
            "status": response.status_code}


def _err(msg: str, status: int = 0) -> dict:
    return {"success": False, "data": None, "error": msg, "status": status}


# ---- Auth ----------------------------------------------------------------

def register(username: str, email: str, password: str) -> dict:
    try:
        r = requests.post(
            f"{BACKEND_URL}/api/auth/register",
            json={"username": username, "email": email, "password": password},
            headers=_headers(),
            timeout=DEFAULT_TIMEOUT,
        )
        return _safe(r)
    except requests.exceptions.ConnectionError:
        return _err("Cannot connect to the backend. Is it running?")
    except requests.exceptions.Timeout:
        return _err("Request timed out.")
    except Exception as e:
        return _err(str(e))


def login(username: str, password: str) -> dict:
    try:
        r = requests.post(
            f"{BACKEND_URL}/api/auth/login",
            json={"username": username, "password": password},
            headers=_headers(),
            timeout=DEFAULT_TIMEOUT,
        )
        return _safe(r)
    except requests.exceptions.ConnectionError:
        return _err("Cannot connect to the backend. Is it running?")
    except requests.exceptions.Timeout:
        return _err("Request timed out.")
    except Exception as e:
        return _err(str(e))


# ---- Pages ---------------------------------------------------------------

def process_webpage(url: str, token: str) -> dict:
    try:
        r = requests.post(
            f"{BACKEND_URL}/api/pages/process",
            json={"url": url},
            headers=_headers(token),
            timeout=PROCESS_TIMEOUT,
        )
        return _safe(r)
    except requests.exceptions.ConnectionError:
        return _err("Cannot connect to the backend.")
    except requests.exceptions.Timeout:
        return _err("Webpage processing timed out. The page may be very large.")
    except Exception as e:
        return _err(str(e))


def process_pdf(file_bytes: bytes, filename: str, token: str) -> dict:
    try:
        r = requests.post(
            f"{BACKEND_URL}/api/pages/process-pdf",
            files={"file": (filename, file_bytes, "application/pdf")},
            headers={"Authorization": f"Bearer {token}"},
            timeout=PROCESS_TIMEOUT,
        )
        return _safe(r)
    except requests.exceptions.ConnectionError:
        return _err("Cannot connect to the backend.")
    except requests.exceptions.Timeout:
        return _err("PDF processing timed out. Please try again.")
    except Exception as e:
        return _err(str(e))


def get_page_status(page_id: int, token: str) -> dict:
    try:
        r = requests.get(
            f"{BACKEND_URL}/api/pages/{page_id}",
            headers=_headers(token),
            timeout=DEFAULT_TIMEOUT,
        )
        return _safe(r)
    except Exception as e:
        return _err(str(e))


def get_pages(token: str) -> dict:
    try:
        r = requests.get(
            f"{BACKEND_URL}/api/pages",
            headers=_headers(token),
            timeout=DEFAULT_TIMEOUT,
        )
        return _safe(r)
    except Exception as e:
        return _err(str(e))


# ---- Chats ---------------------------------------------------------------

def create_chat(page_id: int, token: str) -> dict:
    try:
        r = requests.post(
            f"{BACKEND_URL}/api/chats",
            json={"pageId": page_id},
            headers=_headers(token),
            timeout=DEFAULT_TIMEOUT,
        )
        return _safe(r)
    except Exception as e:
        return _err(str(e))


def get_chats(token: str) -> dict:
    try:
        r = requests.get(
            f"{BACKEND_URL}/api/chats",
            headers=_headers(token),
            timeout=DEFAULT_TIMEOUT,
        )
        return _safe(r)
    except Exception as e:
        return _err(str(e))


def get_chat(chat_id: int, token: str) -> dict:
    try:
        r = requests.get(
            f"{BACKEND_URL}/api/chats/{chat_id}",
            headers=_headers(token),
            timeout=DEFAULT_TIMEOUT,
        )
        return _safe(r)
    except Exception as e:
        return _err(str(e))


def get_chat_messages(chat_id: int, token: str) -> dict:
    try:
        r = requests.get(
            f"{BACKEND_URL}/api/chats/{chat_id}/messages",
            headers=_headers(token),
            timeout=DEFAULT_TIMEOUT,
        )
        return _safe(r)
    except Exception as e:
        return _err(str(e))


def send_message(chat_id: int, question: str, token: str) -> dict:
    try:
        r = requests.post(
            f"{BACKEND_URL}/api/chats/{chat_id}/messages",
            json={"question": question},
            headers=_headers(token),
            timeout=CHAT_TIMEOUT,
        )
        return _safe(r)
    except requests.exceptions.Timeout:
        return _err("AI is taking too long. Please try again.")
    except Exception as e:
        return _err(str(e))


def delete_chat(chat_id: int, token: str) -> dict:
    try:
        r = requests.delete(
            f"{BACKEND_URL}/api/chats/{chat_id}",
            headers=_headers(token),
            timeout=DEFAULT_TIMEOUT,
        )
        return _safe(r)
    except Exception as e:
        return _err(str(e))


# ---- Health --------------------------------------------------------------

def health_check() -> dict:
    try:
        r = requests.get(
            f"{BACKEND_URL}/api/health",
            timeout=5,
        )
        return _safe(r)
    except Exception:
        return _err("Backend unreachable")
