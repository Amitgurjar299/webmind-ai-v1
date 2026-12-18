CREATE TYPE page_status AS ENUM ('PENDING', 'PROCESSING', 'READY', 'FAILED');

CREATE TABLE web_pages (
    id           BIGSERIAL PRIMARY KEY,
    url          TEXT         NOT NULL,
    title        VARCHAR(500),
    content_hash VARCHAR(64),
    status       page_status  NOT NULL DEFAULT 'PENDING',
    error_message TEXT,
    created_at   TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL,
    updated_at   TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

CREATE INDEX idx_web_pages_url          ON web_pages(url);
CREATE INDEX idx_web_pages_content_hash ON web_pages(content_hash);
CREATE INDEX idx_web_pages_status       ON web_pages(status);

COMMENT ON TABLE web_pages IS 'Processed webpages and their metadata';
