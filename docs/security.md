Production should use the exact frontend domain.

## Rate Limiting

Redis-based sliding window:

- Page processing: 10 requests/minute/user
- Chat messages: 30 requests/minute/user

Fail-open: if Redis is unavailable, requests are allowed.

## Prompt Injection

Webpage content is UNTRUSTED DATA:

1. Wrapped in a clearly-labelled section in the prompt
2. System prompt explicitly forbids following instructions in content
3. Claude instructed to ignore "ignore previous instructions" patterns

## SSRF Prevention

The document loader blocks requests to:

- localhost
- 127.0.0.1
- 192.168.x.x
- 10.x.x.x
- 169.254.x.x (AWS metadata)

## Input Validation

All Spring Boot endpoints use Bean Validation:

- @NotBlank, @NotNull, @Email, @Size, @Pattern
- Invalid input returns 400 with field-level error details
- URL must match `^https?://.*`

## Secret Management

- Secrets loaded from environment variables only
- .env is gitignored
- .env.example contains no real values
- JWT secret, DB passwords, AWS keys never appear in logs

## XSS

Streamlit renders content as markdown/text, not raw HTML. Source content is displayed via `st.markdown()` with truncation. No raw HTML from webpages is rendered.

## Request Size Limits

- MAX_PAGE_SIZE: 500,000 characters (large pages truncated)
- MAX_CHAT_MESSAGE_SIZE: 2,000 characters
- Spring Boot default request size applies
