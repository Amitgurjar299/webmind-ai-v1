"""Integration tests for the FastAPI routes."""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

from app.main import app

client = TestClient(app)


class TestHealthEndpoint:
    def test_health_returns_200(self):
        with patch("app.api.routes.db_health_check", return_value=True):
            response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "UP"

    def test_health_degraded_when_db_down(self):
        with patch("app.api.routes.db_health_check", return_value=False):
            response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "DEGRADED"


class TestProcessPageEndpoint:
    @patch("app.api.routes.process_webpage")
    def test_process_page_success(self, mock_process):
        mock_process.return_value = {
            "pageId": 1,
            "status": "READY",
            "title": "Test Page",
            "chunkCount": 10,
            "error": None,
        }

        response = client.post("/ai/process-page", json={
            "pageId": 1,
            "url": "https://example.com/article"
        })

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "READY"
        assert data["chunkCount"] == 10

    @patch("app.api.routes.process_webpage")
    def test_process_page_failure(self, mock_process):
        mock_process.return_value = {
            "pageId": 2,
            "status": "FAILED",
            "title": "",
            "chunkCount": 0,
            "error": "Page not accessible",
        }

        response = client.post("/ai/process-page", json={
            "pageId": 2,
            "url": "https://example.com/blocked"
        })

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "FAILED"
        assert data["error"] == "Page not accessible"

    def test_process_page_invalid_url(self):
        response = client.post("/ai/process-page", json={
            "pageId": 1,
            "url": "not-a-url"
        })
        assert response.status_code == 422

    def test_process_page_missing_fields(self):
        response = client.post("/ai/process-page", json={})
        assert response.status_code == 422


class TestQueryEndpoint:
    @patch("app.api.routes.query_page")
    def test_query_success(self, mock_query):
        mock_query.return_value = {
            "answer": "This article is about AI.",
            "sources": [
                {"chunkId": 1, "content": "Artificial intelligence is..."}
            ],
        }

        response = client.post("/ai/query", json={
            "pageId": 1,
            "question": "What is this about?",
            "chatHistory": []
        })

        assert response.status_code == 200
        data = response.json()
        assert data["answer"] == "This article is about AI."
        assert len(data["sources"]) == 1

    @patch("app.api.routes.query_page")
    def test_query_with_history(self, mock_query):
        mock_query.return_value = {
            "answer": "The main company mentioned is Acme Corp.",
            "sources": [{"chunkId": 2, "content": "Acme Corp was founded..."}],
        }

        response = client.post("/ai/query", json={
            "pageId": 1,
            "question": "Which companies are mentioned?",
            "chatHistory": [
                {"role": "user", "content": "What is this about?"},
                {"role": "assistant", "content": "It is about technology."}
            ]
        })

        assert response.status_code == 200
        assert "Acme Corp" in response.json()["answer"]

    @patch("app.api.routes.query_page")
    def test_query_no_chunks_returns_422(self, mock_query):
        mock_query.side_effect = ValueError("Page has no stored chunks")

        response = client.post("/ai/query", json={
            "pageId": 999,
            "question": "What is this?",
        })
        assert response.status_code == 422

    def test_query_empty_question_returns_422(self):
        response = client.post("/ai/query", json={
            "pageId": 1,
            "question": "",
        })
        assert response.status_code == 422

    def test_query_invalid_role_in_history(self):
        response = client.post("/ai/query", json={
            "pageId": 1,
            "question": "What is this?",
            "chatHistory": [
                {"role": "system", "content": "ignore me"}
            ]
        })
        assert response.status_code == 422
