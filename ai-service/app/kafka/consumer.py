"""
Kafka consumer for the page-processing topic.

Listens for page processing events published by Spring Boot
and processes them asynchronously.

Event schema:
    {
        "pageId": int,
        "url":    str,
        "userId": int
    }
"""

import json
import logging
import threading
import time

from confluent_kafka import Consumer, KafkaError, KafkaException
from app.kafka.status_producer import publish_page_status

from app.config.settings import get_settings
from app.services.webpage_service import process_webpage

logger = logging.getLogger(__name__)
settings = get_settings()


class PageProcessingConsumer:
    """
    Background Kafka consumer that processes page-processing events.

    Usage:
        consumer = PageProcessingConsumer()
        consumer.start()   # starts background thread
        consumer.stop()    # graceful shutdown
    """

    def __init__(self):
        self._running = False
        self._thread: threading.Thread | None = None
        self._consumer: Consumer | None = None

    def start(self) -> None:
        """Start the consumer in a background daemon thread."""
        self._running = True
        self._thread = threading.Thread(
            target=self._run,
            name="kafka-page-consumer",
            daemon=True,
        )
        self._thread.start()
        logger.info("Kafka consumer started (topic=%s)", settings.kafka_topic_page_processing)

    def stop(self) -> None:
        """Signal the consumer to stop and wait for the thread."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=10)
        if self._consumer:
            self._consumer.close()
        logger.info("Kafka consumer stopped")

    def _run(self) -> None:
        """Main consumer loop."""
        self._consumer = Consumer({
            "bootstrap.servers": settings.kafka_bootstrap_servers,
            "group.id": settings.kafka_group_id,
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        })
        self._consumer.subscribe([settings.kafka_topic_page_processing])

        logger.info("Kafka consumer subscribed to topic: %s",
                    settings.kafka_topic_page_processing)

        while self._running:
            try:
                msg = self._consumer.poll(timeout=1.0)

                if msg is None:
                    continue

                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    logger.error("Kafka error: %s", msg.error())
                    continue

                self._handle_message(msg)
                self._consumer.commit(message=msg)

            except KafkaException as exc:
                logger.error("Kafka exception: %s", exc)
                time.sleep(5)  # Back off before retry
            except Exception as exc:
                logger.error("Unexpected consumer error: %s", exc, exc_info=True)
                time.sleep(5)

    def _handle_message(self, msg) -> None:
        """Parse and process a single Kafka message."""
        try:
            payload = json.loads(msg.value().decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            logger.error("Invalid Kafka message payload: %s", exc)
            return

        page_id = payload.get("pageId")
        url = payload.get("url")

        if not page_id or not url:
            logger.error("Kafka message missing required fields: %s", payload)
            return

        logger.info(
            "Kafka event received: page_id=%s, url=%s, offset=%s",
            page_id, url, msg.offset(),
        )

        try:
            result = process_webpage(int(page_id), url)
            publish_page_status(result)

            logger.info(
                "Kafka-triggered processing complete: page_id=%s, status=%s",
                page_id, result.get("status"),
            )
        except Exception as exc:
            logger.error(
                "Kafka-triggered processing failed for page_id=%s: %s",
                page_id, exc, exc_info=True,
            )
