# WebMind AI

WebMind AI is a RAG-based application that lets you process a public webpage **or a PDF** and chat with its content using AWS Bedrock Claude.

## Features

- URL ingestion and RAG
- PDF upload and RAG
- Text extraction and chunking
- AWS Bedrock Titan embeddings
- PostgreSQL + pgvector vector search
- Claude through AWS Bedrock
- Follow-up questions with chat history
- Easy-language explanations
- Summaries and quiz/MCQ generation grounded in retrieved content
- Redis caching/rate limiting
- Kafka-based existing webpage processing flow
- Streamlit frontend

## Architecture

```text
Browser
   |
Streamlit :8501
   |
Spring Boot :8080
   |
   +--> PostgreSQL / pgvector
   +--> Redis
   +--> Kafka
   +--> Python AI Service :8000
            |
            +--> URL/PDF text extraction
            +--> chunking
            +--> Bedrock embeddings
            +--> pgvector storage/retrieval
            +--> Claude via Bedrock
```

Both URL and PDF documents use the same RAG storage and chat flow. Each document has its own page/document ID, so retrieval is isolated to the active source.

## Project Structure

```text
webmind-ai/
├── frontend/
├── backend/                 # Spring Boot API, auth, chat, uploads
├── ai-service/              # FastAPI, RAG, Bedrock, Kafka worker
├── docs/
└── docker-compose.yml
```

## Run with Docker

1. Copy `.env.example` to `.env`.
2. Add your AWS Bedrock credentials and database/JWT values.
3. Run:

```bash
docker compose up --build
```

Open **http://localhost:8501**.

## URL flow

1. Sign in.
2. Select **URL**.
3. Paste a public URL.
4. Process it and wait for `READY`.
5. Ask questions in the chat.

## PDF flow

1. Sign in.
2. Select **PDF**.
3. Upload a text-based PDF.
4. The backend stores it in the shared upload volume.
5. The AI service extracts the PDF text, cleans it, splits it into chunks, creates Bedrock embeddings, and stores the vectors in pgvector.
6. When processing finishes, the normal WebMind chat is opened for that PDF.
7. Ask questions such as:

```text
What is this PDF about?
Summarize this document.
Explain this topic in easy language.
Give me 10 MCQs from this PDF.
What are the important exam topics?
Explain page 12.
What is the difference between X and Y?
Give me an example of that.
```

Answers are grounded in the retrieved content. If the requested information is not present in the retrieved document context, the assistant is instructed not to invent it.

## Environment

Important variables include:

```env
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
BEDROCK_MODEL_ID=anthropic.claude-3-5-sonnet-20241022-v2:0
BEDROCK_EMBEDDING_MODEL_ID=amazon.titan-embed-text-v2:0
BEDROCK_EMBEDDING_DIMENSIONS=1024
CHUNK_SIZE=1000
CHUNK_OVERLAP=150
TOP_K=5
MAX_PDF_SIZE_MB=50
```

Never commit real AWS credentials to GitHub.
