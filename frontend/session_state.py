"""Centralised session state management."""

import streamlit as st


def init_session_state() -> None:
    defaults = {
        # Auth
        "authenticated": False,
        "token": None,
        "username": "",
        "user_id": None,
        # Page routing
        "page": "login",
        # Webpage processing
        "current_page_id": None,
        "current_page_title": "",
        "current_page_url": "",
        "current_source_type": "URL",
        "current_document_name": "",
        "page_processed": False,
        "page_status": "",
        "url_input": "",
        # Chat
        "current_chat_id": None,
        "messages": [],
        "last_sources": [],
        # History view
        "view_chat_id": None,
        "show_history": False,
        # UI
        "processing": False,
        "error_message": "",
        "success_message": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def set_authenticated(token: str, username: str, user_id) -> None:
    st.session_state.authenticated = True
    st.session_state.token = token
    st.session_state.username = username
    st.session_state.user_id = user_id
    st.session_state.page = "main"


def logout() -> None:
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_session_state()


def set_page_processed(page_id: int, title: str, url: str,
                       chat_id: int, status: str = "READY",
                       source_type: str = "URL", document_name: str = "") -> None:
    st.session_state.current_page_id = page_id
    st.session_state.current_page_title = title
    st.session_state.current_page_url = url
    st.session_state.current_source_type = source_type
    st.session_state.current_document_name = document_name or title
    st.session_state.current_chat_id = chat_id
    st.session_state.page_processed = True
    st.session_state.page_status = status
    st.session_state.messages = []
    st.session_state.last_sources = []
    st.session_state.show_history = False


def add_message(role: str, content: str, sources: list = None) -> None:
    st.session_state.messages.append({
        "role": role,
        "content": content,
        "sources": sources or [],
    })
    if sources:
        st.session_state.last_sources = sources


def clear_chat_messages() -> None:
    st.session_state.messages = []
    st.session_state.last_sources = []


def reset_page() -> None:
    st.session_state.current_page_id = None
    st.session_state.current_page_title = ""
    st.session_state.current_page_url = ""
    st.session_state.current_source_type = "URL"
    st.session_state.current_document_name = ""
    st.session_state.page_processed = False
    st.session_state.page_status = ""
    st.session_state.url_input = ""
    st.session_state.current_chat_id = None
    st.session_state.messages = []
    st.session_state.last_sources = []
    st.session_state.show_history = False


def set_error(msg: str) -> None:
    st.session_state.error_message = msg
    st.session_state.success_message = ""


def set_success(msg: str) -> None:
    st.session_state.success_message = msg
    st.session_state.error_message = ""


def clear_notifications() -> None:
    st.session_state.error_message = ""
    st.session_state.success_message = ""
