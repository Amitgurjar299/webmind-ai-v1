"""Tests for the Kafka consumer."""

import json
import pytest
from unittest.mock import MagicMock, patch

from app.kafka.consumer import PageProcessingConsumer


class TestPageProcessingConsumer:

    @patch("app.services.webpage_service.process_webpage")
    def test_handle_valid_message(self, mock_process):
        mock_process.return_value = {
            "pageId": 1, "status": "READY",
            "title": "Test", "chunkCount": 5
        }

        consumer = PageProcessingConsumer()

        msg = MagicMock()
        msg.value.return_value = json.dumps({
            "pageId": 1,
            "url": "https://example.com",
            "userId": 42,
        }).encode("utf-8")
        msg.offset.return_value = 0

        consumer._handle_message(msg)

        mock_process.assert_called_once_with(1, "https://example.com")

    def test_handle_invalid_json(self):
        consumer = PageProcessingConsumer()

        msg = MagicMock()
        msg.value.return_value = b"not json at all {{{"

        # Should not raise — just log error
        consumer._handle_message(msg)

    def test_handle_missing_fields(self):
        consumer = PageProcessingConsumer()

        msg = MagicMock()
        msg.value.return_value = json.dumps({"userId": 42}).encode("utf-8")

        # Should not raise — just log error
        consumer._handle_message(msg)

    @patch("app.services.webpage_service.process_webpage")
    def test_handle_processing_failure(self, mock_process):
        mock_process.side_effect = Exception("Bedrock unavailable")

        consumer = PageProcessingConsumer()

        msg = MagicMock()
        msg.value.return_value = json.dumps({
            "pageId": 99,
            "url": "https://example.com",
            "userId": 1,
        }).encode("utf-8")
        msg.offset.return_value = 1

        # Should not raise — consumer must not crash
        consumer._handle_message(msg)
