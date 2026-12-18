CREATE TYPE message_role AS ENUM ('USER', 'ASSISTANT');

CREATE TABLE chat_messages (
    id              BIGSERIAL PRIMARY KEY,
    chat_session_id BIGINT       NOT NULL REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role            message_role NOT NULL,
    content         TEXT         NOT NULL,
    created_at      TIMESTAMP WITH TIME ZONE DEFAULT NOW() NOT NULL
);

CREATE INDEX idx_chat_messages_session_id ON chat_messages(chat_session_id);
CREATE INDEX idx_chat_messages_created_at ON chat_messages(chat_session_id, created_at);

COMMENT ON TABLE chat_messages IS 'Individual messages within a chat session';
