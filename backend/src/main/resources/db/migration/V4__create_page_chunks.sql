CREATE TABLE page_chunks (
    id          BIGSERIAL PRIMARY KEY,
    page_id     BIGINT       NOT NULL REFERENCES web_pages(id) ON DELETE CASCADE,
    chunk_index INTEGER      NOT NULL,
    content     TEXT         NOT NULL,
    embedding   vector(1024),
    metadata    JSONB,
    created_at  TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    UNIQUE (page_id, chunk_index)
);

-- IVFFlat index for approximate nearest-neighbor search
-- Lists should be roughly sqrt(number_of_rows)
CREATE INDEX idx_page_chunks_page_id  ON page_chunks(page_id);
CREATE INDEX idx_page_chunks_embedding
    ON page_chunks USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);

COMMENT ON TABLE page_chunks IS 'Text chunks with vector embeddings from processed webpages';
