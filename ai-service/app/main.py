"""
WebMind AI Service - FastAPI Application Entry Point
"""

import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.kafka.consumer import PageProcessingConsumer

# ---------------------------------------------------------------------------
# Logging configuration
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Kafka consumer (started at application startup)
# ---------------------------------------------------------------------------
kafka_consumer = PageProcessingConsumer()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown."""
    logger.info("WebMind AI Service starting...")

    # Start Kafka consumer background thread
    try:
        kafka_consumer.start()
        logger.info("Kafka consumer started")
    except Exception as exc:
        logger.warning("Kafka consumer failed to start: %s. Continuing without it.", exc)

    yield

    # Shutdown
    logger.info("WebMind AI Service shutting down...")
    try:
        kafka_consumer.stop()
    except Exception as exc:
        logger.warning("Error stopping Kafka consumer: %s", exc)


# ---------------------------------------------------------------------------
# FastAPI Application
# ---------------------------------------------------------------------------
app = FastAPI(
    title="WebMind AI Service",
    description="LangChain RAG pipeline with AWS Bedrock Claude",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS — internal service, accept only internal calls
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://backend:8080", "http://localhost:8080"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Routes
app.include_router(router)
