import json
import logging

from confluent_kafka import Producer

from app.config.settings import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

_producer = Producer({
    "bootstrap.servers": settings.kafka_bootstrap_servers
})


def publish_page_status(result: dict) -> None:
    page_id = result["pageId"]

    event = {
        "pageId": page_id,
        "status": result["status"],
        "title": result.get("title", ""),
        "error": result.get("error"),
    }

    _producer.produce(
        settings.kafka_topic_page_status,
        key=str(page_id),
        value=json.dumps(event),
    )
    _producer.flush()

    logger.info(
        "Published page status: page_id=%s status=%s",
        page_id,
        result["status"],
    )