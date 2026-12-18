ALTER TABLE web_pages ALTER COLUMN url DROP NOT NULL;

ALTER TABLE web_pages
    ADD COLUMN source_type VARCHAR(10) NOT NULL DEFAULT 'URL';

ALTER TABLE web_pages
    ADD COLUMN original_filename VARCHAR(512);

CREATE INDEX idx_web_pages_source_type ON web_pages(source_type);
