"""
FastAPI route definitions for the AI service.
"""

import logging
from typing import Any

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, field_validator

from app.database.vector_store import health_check as db_health_check
from app.services.webpage_service import process_webpage
from app.services.pdf_service import process_pdf
from app.services.rag_service import query_page

logger = logging.getLogger(__name__)
router = APIRouter()


# ---------------------------------------------------------------------------
# Request / Response Models
# ---------------------------------------------------------------------------

class ProcessPageRequest(BaseModel):
    pageId: int = Field(..., gt=0)
    url: str = Field(..., min_length=7, max_length=2048)

    @field_validator("url")
    @classmethod
    def url_must_be_http(cls, v: str) -> str:
        if not v.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return v.strip()




class ProcessPdfRequest(BaseModel):
    pageId: int = Field(..., gt=0)
    filePath: str = Field(..., min_length=1)
    originalFilename: str = Field(..., min_length=1, max_length=512)


class ProcessPageResponse(BaseModel):
    pageId: int
    status: str
    title: str
    chunkCount: int
    error: str | None = None


class ChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=10000)


class QueryRequest(BaseModel):
    pageId: int = Field(..., gt=0)
    question: str = Field(..., min_length=1, max_length=2000)
    chatHistory: list[ChatMessage] = Field(default_factory=list)


class SourceItem(BaseModel):
    chunkId: int
    content: str


class QueryResponse(BaseModel):
    answer: str
    sources: list[SourceItem]


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@router.get("/health")
def health() -> dict[str, Any]:
    """Health check endpoint."""
    db_ok = db_health_check()
    return {
        "status": "UP" if db_ok else "DEGRADED",
        "database": "UP" if db_ok else "DOWN",
        "service": "webmind-ai",
    }


@router.post(
    "/ai/process-page",
    response_model=ProcessPageResponse,
    status_code=status.HTTP_200_OK,
)
def process_page_endpoint(request: ProcessPageRequest) -> ProcessPageResponse:
    """
    Load, clean, chunk, embed, and store a webpage.

    Called by Spring Boot after publishing a Kafka event.
    """
    logger.info("process-page endpoint called: page_id=%d url=%s",
                request.pageId, request.url)

    result = process_webpage(request.pageId, request.url)

    if result["status"] == "FAILED":
        logger.warning("Page processing failed: page_id=%d error=%s",
                       request.pageId, result.get("error"))

    return ProcessPageResponse(
        pageId=result["pageId"],
        status=result["status"],
        title=result.get("title", ""),
        chunkCount=result.get("chunkCount", 0),
        error=result.get("error"),
    )




@router.post(
    "/ai/process-pdf",
    response_model=ProcessPageResponse,
    status_code=status.HTTP_200_OK,
)
def process_pdf_endpoint(request: ProcessPdfRequest) -> ProcessPageResponse:
    logger.info("process-pdf endpoint called: page_id=%d file=%s", request.pageId, request.originalFilename)
    result = process_pdf(request.pageId, request.filePath, request.originalFilename)
    return ProcessPageResponse(
        pageId=result["pageId"],
        status=result["status"],
        title=result.get("title", request.originalFilename),
        chunkCount=result.get("chunkCount", 0),
        error=result.get("error"),
    )


@router.post(
    "/ai/query",
    response_model=QueryResponse,
    status_code=status.HTTP_200_OK,
)
def query_endpoint(request: QueryRequest) -> QueryResponse:
    """
    Run RAG query against a processed webpage.
    """
    logger.info("query endpoint called: page_id=%d question_len=%d",
                request.pageId, len(request.question))

    history = [
        {"role": m.role, "content": m.content}
        for m in request.chatHistory
    ]

    try:
        result = query_page(
            page_id=request.pageId,
            question=request.question,
            chat_history=history,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        )
    except Exception as exc:
        logger.error("RAG query failed: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service temporarily unavailable. Please try again.",
        )

    sources = [
        SourceItem(chunkId=s["chunkId"], content=s["content"])
        for s in result.get("sources", [])
    ]

    return QueryResponse(
        answer=result["answer"],
        sources=sources,
    )
