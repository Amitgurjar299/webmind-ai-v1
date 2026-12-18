## Component Responsibilities

### Streamlit (Port 8501)
- All user interaction
- URL input and validation
- Progress polling
- Chat display
- Source display
- Session state

### Spring Boot (Port 8080)
- REST API gateway
- Authentication (JWT/BCrypt)
- Authorization (chat ownership)
- Database (JPA + Flyway)
- Redis (rate limiting + caching)
- Kafka producer (page events)
- HTTP client to AI service

### Python AI Service (Port 8000)
- Webpage loading (requests + BeautifulSoup)
- Text cleaning
- Chunking (LangChain RecursiveCharacterTextSplitter)
- Embedding (AWS Bedrock Titan)
- Vector storage (pgvector)
- RAG retrieval
- Claude prompting
- Kafka consumer

### PostgreSQL + pgvector
- All relational data
- Vector embeddings (ivfflat index)
- Flyway migrations

### Redis
- Rate limiting counters (TTL 1 min)
- Page response caching (TTL 24 hours)

### Kafka
- Async page-processing events
- Decouples Spring Boot from AI processing

## Webpage Processing Flow
