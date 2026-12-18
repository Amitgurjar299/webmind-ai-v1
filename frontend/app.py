"""
WebMind AI - Streamlit Frontend
================================
Entry point: streamlit run app.py
"""

import time
import streamlit as st

import api_client as api
import session_state as ss
import utils

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="WebMind AI",
    page_icon="🌐",
    layout="centered",
    initial_sidebar_state="auto",
)

# ---------------------------------------------------------------------------
# CSS
# ---------------------------------------------------------------------------
st.markdown("""
<style>
    .main-title { font-size: 2.2rem; font-weight: 700; color: #1a1a2e; }
    .sub-title   { font-size: 1.1rem; color: #555; margin-top: -10px; }
    .status-ready   { color: #28a745; font-weight: 600; }
    .status-pending { color: #ffc107; font-weight: 600; }
    .status-failed  { color: #dc3545; font-weight: 600; }
    .source-card {
        background: #f8f9fa;
        border-left: 4px solid #007bff;
        padding: 8px 12px;
        margin: 6px 0;
        border-radius: 0 6px 6px 0;
        font-size: 0.88rem;
        color: #333;
    }
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Init state
# ---------------------------------------------------------------------------
ss.init_session_state()


# ===========================================================================
# PAGES
# ===========================================================================

def render_login():
    st.markdown('<div class="main-title">🌐 WebMind AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Chat With Any Webpage</div>', unsafe_allow_html=True)
    st.markdown("---")

    tab_login, tab_register = st.tabs(["Sign In", "Create Account"])

    # ---- Login tab ----
    with tab_login:
        st.markdown("### Welcome back")
        username = st.text_input("Username", key="li_user")
        password = st.text_input("Password", type="password", key="li_pass")

        if st.button("Login", type="primary", use_container_width=True, key="btn_login"):
            if not username.strip() or not password.strip():
                st.error("Please enter username and password.")
            else:
                with st.spinner("Signing in…"):
                    result = api.login(username.strip(), password.strip())
                if result["success"]:
                    data = result["data"]
                    token = (data.get("token")
                             or data.get("accessToken")
                             or data.get("jwt", ""))
                    ss.set_authenticated(
                        token=token,
                        username=data.get("username", username),
                        user_id=data.get("userId") or data.get("id"),
                    )
                    st.rerun()
                else:
                    st.error(f"Login failed: {result['error']}")

    # ---- Register tab ----
    with tab_register:
        st.markdown("### Create your account")
        r_user = st.text_input("Username", key="reg_user")
        r_email = st.text_input("Email", key="reg_email")
        r_pass = st.text_input("Password", type="password", key="reg_pass")
        r_confirm = st.text_input("Confirm Password", type="password", key="reg_confirm")

        if st.button("Register", type="primary", use_container_width=True, key="btn_register"):
            err = None
            if not r_user.strip():
                err = "Username is required."
            elif not r_email.strip() or "@" not in r_email:
                err = "Valid email is required."
            elif r_pass != r_confirm:
                err = "Passwords do not match."
            else:
                err = utils.validate_password(r_pass)

            if err:
                st.error(err)
            else:
                with st.spinner("Creating account…"):
                    result = api.register(r_user.strip(), r_email.strip(), r_pass)
                if result["success"]:
                    st.success("Account created! Please sign in.")
                else:
                    st.error(f"Registration failed: {result['error']}")


# ---------------------------------------------------------------------------
# Main App
# ---------------------------------------------------------------------------

def render_main():
    _render_sidebar()

    if st.session_state.show_history:
        _render_history()
    elif not st.session_state.page_processed:
        _render_source_input()
    else:
        _render_chat_page()


def _render_sidebar():
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.username}")
        st.caption(f"WebMind AI")
        st.markdown("---")

        if st.button("🏠 Home / New Page", use_container_width=True):
            ss.reset_page()
            st.rerun()

        if st.button("📋 Chat History", use_container_width=True):
            st.session_state.show_history = True
            st.rerun()

        if st.session_state.page_processed:
            st.markdown("---")
            label = "Active PDF" if st.session_state.current_source_type == "PDF" else "Active Page"
            st.markdown(f"**{label}**")
            active_name = st.session_state.current_document_name or st.session_state.current_page_url
            st.caption(utils.truncate(active_name, 35))
            status = st.session_state.page_status
            if status == "READY":
                st.markdown('<span class="status-ready">✅ READY</span>',
                            unsafe_allow_html=True)
            elif status == "PROCESSING":
                st.markdown('<span class="status-pending">⏳ PROCESSING</span>',
                            unsafe_allow_html=True)

        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            ss.logout()
            st.rerun()


def _render_source_input():
    st.markdown('<div class="main-title">🌐 WebMind AI</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Chat With Any Webpage or PDF</div>', unsafe_allow_html=True)
    st.markdown("---")

    tab_url, tab_pdf = st.tabs(["🔗 URL", "📄 PDF"])

    with tab_url:
        st.markdown("### Enter a Webpage URL")
        st.markdown("Paste any public webpage URL. WebMind AI will read it and answer your questions.")
        url = st.text_input(
            "URL",
            placeholder="https://example.com/article",
            value=st.session_state.url_input,
            label_visibility="collapsed",
        )
        st.session_state.url_input = url
        if st.button("🚀 Process Webpage", type="primary", use_container_width=True, key="process_url"):
            _handle_process(url)

    with tab_pdf:
        st.markdown("### Upload a PDF")
        st.markdown("Upload a text-based PDF and ask questions about its content.")
        uploaded = st.file_uploader("Choose a PDF file", type=["pdf"], key="pdf_upload")
        if st.button("📄 Process PDF", type="primary", use_container_width=True, key="process_pdf"):
            if uploaded is None:
                st.error("Please choose a PDF file first.")
            else:
                _handle_process_pdf(uploaded)

    with st.expander("💡 Examples"):
        st.markdown("""
- **URL:** What is this article about?
- **PDF:** Summarize this document.
- **PDF:** Explain this topic in easy language.
- **PDF:** Give me 10 MCQs from this PDF.
- **PDF:** What are the important exam topics?
        """)


def _handle_process_pdf(uploaded_file):
    progress = st.progress(0, text="Starting…")
    progress.progress(20, text="📤 Uploading PDF to backend…")
    result = api.process_pdf(uploaded_file.getvalue(), uploaded_file.name, st.session_state.token)
    if not result["success"]:
        progress.empty()
        st.error(f"❌ PDF processing failed: {result['error']}")
        return

    data = result["data"]
    page_id = data.get("pageId") or data.get("id")
    title = data.get("title") or uploaded_file.name
    status = data.get("status", "PROCESSING")
    progress.progress(70, text=f"⚙️ Processing PDF… ({status})")

    if status == "FAILED":
        progress.empty()
        st.error(f"❌ PDF processing failed: {data.get('errorMessage', 'Unknown error')}")
        return

    chat_result = api.create_chat(page_id, st.session_state.token)
    if not chat_result["success"]:
        progress.empty()
        st.error(f"❌ Could not create chat: {chat_result['error']}")
        return

    chat_id = chat_result["data"].get("id") or chat_result["data"].get("chatId")
    progress.progress(100, text="✅ PDF ready!")
    time.sleep(0.4)
    progress.empty()

    ss.set_page_processed(
        page_id=page_id,
        title=title,
        url="",
        chat_id=chat_id,
        status="READY",
        source_type="PDF",
        document_name=uploaded_file.name,
    )
    st.rerun()


def _handle_process(raw_url: str):
    url = utils.normalise_url(raw_url)
    if not utils.is_valid_url(url):
        st.error("Please enter a valid URL (e.g. https://example.com/article).")
        return

    progress = st.progress(0, text="Starting…")

    # Step 1 – submit to backend
    progress.progress(20, text="📤 Submitting URL to backend…")
    process_result = api.process_webpage(url, st.session_state.token)

    if not process_result["success"]:
        progress.empty()
        st.error(f"❌ Processing failed: {process_result['error']}")
        return

    page_data = process_result["data"]
    page_id = page_data.get("pageId") or page_data.get("id")
    title = page_data.get("title") or ""
    status = page_data.get("status", "PENDING")

    progress.progress(40, text="⏳ Webpage submitted. Waiting for processing…")

    # Step 2 – poll for READY status (max 120 seconds)
    if status not in ("READY", "FAILED"):
        max_polls = 24  # 24 × 5s = 120s
        for i in range(max_polls):
            time.sleep(5)
            poll = api.get_page_status(page_id, st.session_state.token)
            if poll["success"]:
                status = poll["data"].get("status", status)
                title = poll["data"].get("title") or title
                pct = 40 + int((i + 1) / max_polls * 50)
                progress.progress(pct, text=f"🔄 Processing… ({status})")
                if status in ("READY", "FAILED"):
                    break

    progress.progress(95, text="💬 Creating chat session…")

    if status == "FAILED":
        progress.empty()
        st.error("❌ Webpage processing failed. The page may be inaccessible.")
        return

    # Step 3 – create chat session
    chat_result = api.create_chat(page_id, st.session_state.token)
    if not chat_result["success"]:
        progress.empty()
        st.error(f"❌ Could not create chat: {chat_result['error']}")
        return

    chat_id = (chat_result["data"].get("id")
               or chat_result["data"].get("chatId"))

    progress.progress(100, text="✅ Ready!")
    time.sleep(0.5)
    progress.empty()

    ss.set_page_processed(
        page_id=page_id,
        title=utils.format_page_title(title, url),
        url=url,
        chat_id=chat_id,
        status="READY",
        source_type="URL",
        document_name=utils.format_page_title(title, url),
    )
    st.rerun()


def _render_chat_page():
    # Header
    st.markdown(f"### 💬 Chat: {st.session_state.current_page_title}")
    if st.session_state.current_source_type == "PDF":
        st.caption(f"📄 {utils.truncate(st.session_state.current_document_name, 70)}")
    else:
        st.caption(f"🔗 {utils.truncate(st.session_state.current_page_url, 70)}")

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🔄 New Chat (same page)"):
            _start_new_chat_same_page()
    with col2:
        if st.button("📄 Process New Source"):
            ss.reset_page()
            st.rerun()

    st.markdown("---")

    # Message history
    _render_messages()

    # Input
    question = st.chat_input("Ask a question about this source…")
    if question:
        _handle_question(question.strip())

    # Sources from last answer
    if st.session_state.last_sources:
        _render_sources(st.session_state.last_sources)


def _start_new_chat_same_page():
    with st.spinner("Starting new chat…"):
        result = api.create_chat(
            st.session_state.current_page_id,
            st.session_state.token,
        )
    if result["success"]:
        chat_id = result["data"].get("id") or result["data"].get("chatId")
        st.session_state.current_chat_id = chat_id
        ss.clear_chat_messages()
        st.rerun()
    else:
        st.error(result["error"])


def _render_messages():
    messages = st.session_state.messages

    if not messages:
        st.info("👋 Ask your first question about this webpage!")
        return

    for msg in messages:
        role = msg["role"]
        content = msg["content"]
        with st.chat_message(role, avatar=utils.role_avatar(role)):
            st.markdown(content)


def _handle_question(question: str):
    if not question:
        return

    # Add user message
    ss.add_message("user", question)

    # Get AI response
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("🤔 Thinking…"):
            result = api.send_message(
                st.session_state.current_chat_id,
                question,
                st.session_state.token,
            )

    if result["success"]:
        data = result["data"]
        answer = (data.get("answer")
                  or data.get("response")
                  or data.get("content")
                  or "I could not generate an answer. Please try again.")
        sources = utils.format_source_objects(
            data.get("sources") or []
        )
        ss.add_message("assistant", answer, sources)
    else:
        error_answer = f"⚠️ Error: {result['error']}"
        ss.add_message("assistant", error_answer)

    st.rerun()


def _render_sources(sources: list):
    if not sources:
        return
    with st.expander(f"📚 Sources used ({len(sources)} chunks)", expanded=False):
        for i, src in enumerate(sources, 1):
            if isinstance(src, dict):
                content = src.get("content", "")
                chunk_id = src.get("chunkId", "")
                label = f"**#{i}**" + (f" (chunk {chunk_id})" if chunk_id else "")
            else:
                content = str(src)
                label = f"**#{i}**"
            st.markdown(
                f'<div class="source-card">{label}<br>{utils.truncate(content, 300)}</div>',
                unsafe_allow_html=True,
            )


def _render_history():
    st.markdown("### 📋 Chat History")
    st.markdown("---")

    if st.button("← Back"):
        st.session_state.show_history = False
        st.rerun()

    with st.spinner("Loading your chats…"):
        result = api.get_chats(st.session_state.token)

    if not result["success"]:
        st.error(f"Could not load history: {result['error']}")
        return

    chats = result["data"]
    if isinstance(chats, dict):
        chats = chats.get("chats") or chats.get("content") or []

    if not chats:
        st.info("No previous chats found.")
        return

    for chat in chats:
        chat_id = chat.get("id") or chat.get("chatId")
        page_title = (chat.get("pageTitle")
                      or chat.get("page", {}).get("title", "")
                      or f"Page {chat.get('pageId', '')}")
        created_at = chat.get("createdAt", "")

        col1, col2, col3 = st.columns([3, 2, 1])
        with col1:
            st.markdown(f"**{utils.truncate(page_title, 40)}**")
            st.caption(f"Chat #{chat_id} • {str(created_at)[:10]}")
        with col2:
            if st.button(f"Open", key=f"open_{chat_id}"):
                _load_existing_chat(chat_id)
        with col3:
            if st.button("🗑️", key=f"del_{chat_id}"):
                api.delete_chat(chat_id, st.session_state.token)
                st.rerun()
        st.markdown("---")


def _load_existing_chat(chat_id: int):
    """Load an existing chat and its messages."""
    with st.spinner("Loading chat…"):
        chat_result = api.get_chat(chat_id, st.session_state.token)
        msg_result = api.get_chat_messages(chat_id, st.session_state.token)

    if not chat_result["success"]:
        st.error(chat_result["error"])
        return

    chat_data = chat_result["data"]
    page_id = chat_data.get("pageId") or chat_data.get("page", {}).get("id")
    page_title = (chat_data.get("pageTitle")
                  or chat_data.get("page", {}).get("title", "")
                  or "")
    page_url = (chat_data.get("pageUrl")
                or chat_data.get("page", {}).get("url", ""))
    source_type = chat_data.get("sourceType") or chat_data.get("page", {}).get("sourceType") or ("PDF" if not page_url else "URL")
    document_name = chat_data.get("originalFilename") or chat_data.get("page", {}).get("originalFilename") or page_title

    # Restore messages
    messages = []
    if msg_result["success"]:
        raw_msgs = msg_result["data"]
        if isinstance(raw_msgs, dict):
            raw_msgs = raw_msgs.get("messages") or raw_msgs.get("content") or []
        for m in raw_msgs:
            role = m.get("role", "").lower()
            if role in ("user", "assistant"):
                messages.append({
                    "role": role,
                    "content": m.get("content", ""),
                    "sources": [],
                })

    st.session_state.current_page_id = page_id
    st.session_state.current_page_title = utils.format_page_title(page_title, page_url)
    st.session_state.current_page_url = page_url
    st.session_state.current_source_type = source_type
    st.session_state.current_document_name = document_name
    st.session_state.current_chat_id = chat_id
    st.session_state.page_processed = True
    st.session_state.page_status = "READY"
    st.session_state.messages = messages
    st.session_state.last_sources = []
    st.session_state.show_history = False
    st.rerun()


# ===========================================================================
# Router
# ===========================================================================

def main():
    if not st.session_state.authenticated:
        render_login()
    else:
        render_main()


if __name__ == "__main__":
    main()
