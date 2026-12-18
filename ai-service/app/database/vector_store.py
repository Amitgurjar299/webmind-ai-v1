"""
PostgreSQL + pgvector database layer.

Handles:
- Connection pool management
- Chunk insertion
- Vector similarity search
- Page chunk deletion
"""

import logging
from typing import Any

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    create_engine, text, Column, Integer, BigInteger,
    Text, DateTime, Index
)
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


# ---------------------------------------------------------------------------
# SQLAlchemy Engine
# ---------------------------------------------------------------------------

def _create_engine():
    return create_engine(
        settings.database_url,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True,
        echo=False,
    )


_engine = None
_SessionLocal = None


def get_engine():
    global _engine
    if _engine is None:
        _engine = _create_engine()
    return _engine


def get_session() -> Session:
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(bind=get_engine(), autocommit=False, autoflush=False)
    return _SessionLocal()


# ---------------------------------------------------------------------------
# ORM Model (mirrors the Flyway migration)
# ---------------------------------------------------------------------------

class Base(DeclarativeBase):
    pass


class PageChunkORM(Base):
    __tablename__ = "page_chunks"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    page_id = Column(BigInteger, nullable=False)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(settings.bedrock_embedding_dimensions))
    metadata_ = Column("metadata", Text)


# ---------------------------------------------------------------------------
# Public Functions
# ---------------------------------------------------------------------------

def health_check() -> bool:
    """Return True if the database is reachable."""
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as exc:
        logger.error("Database health check failed: %s", exc)
        return False


def delete_chunks_for_page(page_id: int) -> int:
    """Delete all chunks for a given page. Returns count deleted."""
    with get_session() as session:
        result = session.execute(
            text("DELETE FROM page_chunks WHERE page_id = :page_id"),
            {"page_id": page_id},
        )
        session.commit()
        count = result.rowcount
        logger.info("Deleted %d chunks for page_id=%d", count, page_id)
        return count


def insert_chunks(page_id: int, chunks_with_embeddings: list[dict]) -> list[int]:
    """
    Insert a list of chunk dicts into page_chunks.

    Each dict must have:
        chunk_index : int
        content     : str
        embedding   : list[float]
        metadata    : str | None
    """
    inserted_ids = []

    with get_session() as session:
        for chunk in chunks_with_embeddings:
            row = PageChunkORM(
                page_id=page_id,
                chunk_index=chunk["chunk_index"],
                content=chunk["content"],
                embedding=chunk["embedding"],
                metadata_=chunk.get("metadata"),
            )
            session.add(row)
            session.flush()
            inserted_ids.append(row.id)
        session.commit()

    logger.info("Inserted %d chunks for page_id=%d", len(inserted_ids), page_id)
    return inserted_ids


def similarity_search(
    page_id: int,
    query_embedding: list[float],
    top_k: int,
) -> list[dict[str, Any]]:
    """
    Find the top_k most similar chunks for a given page using cosine similarity.
    Returns list of dicts with: id, chunk_index, content, similarity
    """
    embedding_str = "[" + ",".join(str(x) for x in query_embedding) + "]"

    sql = text("""
        SELECT
            id,
            chunk_index,
            content,
            1 - (embedding <=> :embedding ::vector) AS similarity
        FROM page_chunks
        WHERE page_id = :page_id
          AND embedding IS NOT NULL
        ORDER BY embedding <=> :embedding ::vector
        LIMIT :top_k
    """)

    with get_session() as session:
        result = session.execute(sql, {
            "embedding": embedding_str,
            "page_id": page_id,
            "top_k": top_k,
        })
        rows = result.fetchall()

    chunks = [
        {
            "id": row.id,
            "chunk_index": row.chunk_index,
            "content": row.content,
            "similarity": float(row.similarity),
        }
        for row in rows
    ]
    logger.debug("Similarity search returned %d chunks for page_id=%d", len(chunks), page_id)
    return chunks


def get_chunks_for_page(page_id: int) -> list[dict[str, Any]]:
    """Return all chunks for a page (for debugging / reprocessing)."""
    with get_session() as session:
        rows = session.execute(
            text("SELECT id, chunk_index, content FROM page_chunks "
                 "WHERE page_id = :page_id ORDER BY chunk_index"),
            {"page_id": page_id},
        ).fetchall()
    return [{"id": r.id, "chunk_index": r.chunk_index, "content": r.content} for r in rows]


def count_chunks_for_page(page_id: int) -> int:
    """Return the number of chunks stored for a page."""
    with get_session() as session:
        result = session.execute(
            text("SELECT COUNT(*) FROM page_chunks WHERE page_id = :page_id"),
            {"page_id": page_id},
        )
        return result.scalar() or 0
