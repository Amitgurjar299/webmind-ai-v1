"""
LangChain RAG chain.

Combines:
- Vector retrieval from pgvector
- Prompt construction with security controls
- Claude via AWS Bedrock
- Source extraction
"""

import logging
from typing import Any

from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from app.config.settings import get_settings
from app.models.bedrock import get_llm
from app.rag.prompts import RAG_PROMPT, build_context
from app.rag.retriever import retrieve_relevant_chunks

logger = logging.getLogger(__name__)
settings = get_settings()


def _build_chat_history(raw_history: list[dict]) -> list:
    """Convert chat history dicts to LangChain message objects."""
    messages = []
    limit = settings.max_history_messages
    # Take last N messages
    recent = raw_history[-limit:] if len(raw_history) > limit else raw_history

    for entry in recent:
        role = entry.get("role", "").lower()
        content = entry.get("content", "")
        if not content:
            continue
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))
        # Skip unknown roles

    return messages


def run_rag(
    page_id: int,
    question: str,
    chat_history: list[dict] | None = None,
) -> dict[str, Any]:
    """
    Execute the full RAG pipeline:

    question → embed → retrieve → build context → Claude → answer

    Returns:
        {
            "answer": str,
            "sources": [{"chunkId": int, "content": str}]
        }
    """
    if chat_history is None:
        chat_history = []

    logger.info("Running RAG: page_id=%d, question_len=%d", page_id, len(question))

    # 1. Retrieve relevant chunks
    retrieved_chunks = retrieve_relevant_chunks(page_id, question)

    if not retrieved_chunks:
        return {
            "answer": (
                "I could not find relevant content from this document to answer "
                "your question. The page may not contain information about this topic."
            ),
            "sources": [],
        }

    # 2. Build context string (untrusted data injected into the prompt template)
    context = build_context(retrieved_chunks)

    # 3. Build LangChain messages history
    lc_history = _build_chat_history(chat_history)

    # 4. Format the prompt
    prompt_value = RAG_PROMPT.format_messages(
        context=context,
        chat_history=lc_history,
        question=question,
    )

    # 5. Call Claude via Bedrock
    llm = get_llm()
    output_parser = StrOutputParser()

    try:
        response = llm.invoke(prompt_value)
        answer = output_parser.invoke(response)
    except Exception as exc:
        logger.error("Bedrock invocation failed: %s", exc)
        raise

    # 6. Build source list
    sources = [
        {"chunkId": chunk["id"], "content": chunk["content"]}
        for chunk in retrieved_chunks
    ]

    logger.info(
        "RAG complete: page_id=%d, answer_len=%d, sources=%d",
        page_id, len(answer), len(sources),
    )

    return {
        "answer": answer,
        "sources": sources,
    }
