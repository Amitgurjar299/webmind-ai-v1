"""Tests for the document loader."""

import pytest
from unittest.mock import patch, MagicMock

from app.rag.document_loader import (
    load_webpage,
    DocumentLoadError,
    _validate_url,
    _extract_text_from_html,
    _extract_title,
)


class TestValidateUrl:
    def test_valid_https_url(self):
        # Should not raise
        _validate_url("https://example.com/article")

    def test_valid_http_url(self):
        _validate_url("http://example.com")

    def test_invalid_scheme_raises(self):
        with pytest.raises(DocumentLoadError):
            _validate_url("ftp://example.com")

    def test_localhost_blocked(self):
        with pytest.raises(DocumentLoadError):
            _validate_url("http://localhost:8080/secret")

    def test_private_ip_blocked(self):
        with pytest.raises(DocumentLoadError):
            _validate_url("http://192.168.1.1/admin")

    def test_loopback_blocked(self):
        with pytest.raises(DocumentLoadError):
            _validate_url("http://127.0.0.1/api")


class TestExtractTextFromHtml:
    def test_extracts_paragraph_text(self):
        html = "<html><body><p>Hello world this is content</p></body></html>"
        result = _extract_text_from_html(html, "http://example.com")
        assert "Hello world" in result

    def test_removes_script_tags(self):
        html = "<html><body><p>Content</p><script>alert('xss')</script></body></html>"
        result = _extract_text_from_html(html, "http://example.com")
        assert "alert" not in result
        assert "Content" in result

    def test_removes_style_tags(self):
        html = "<html><head><style>body{color:red}</style></head><body><p>Text</p></body></html>"
        result = _extract_text_from_html(html, "http://example.com")
        assert "color" not in result

    def test_extracts_article_content_preferentially(self):
        html = """<html><body>
            <nav>Nav content should be excluded</nav>
            <article>Main article content here</article>
        </body></html>"""
        result = _extract_text_from_html(html, "http://example.com")
        assert "Main article content" in result


class TestExtractTitle:
    def test_extracts_title_tag(self):
        html = "<html><head><title>My Page Title</title></head><body></body></html>"
        assert _extract_title(html) == "My Page Title"

    def test_falls_back_to_h1(self):
        html = "<html><body><h1>Article Heading</h1></body></html>"
        assert _extract_title(html) == "Article Heading"

    def test_returns_none_for_empty_html(self):
        assert _extract_title("") is None


class TestLoadWebpage:
    @patch("app.rag.document_loader.requests.get")
    def test_successful_load(self, mock_get):
        mock_response = MagicMock()
        mock_response.ok = True
        mock_response.status_code = 200
        mock_response.headers = {"Content-Type": "text/html; charset=utf-8"}
        mock_response.text = """
            <html>
            <head><title>Test Article</title></head>
            <body>
                <article>
                    <p>This is a detailed test article with enough content to pass validation.
                    It discusses many interesting topics and has substantial text.</p>
                    <p>More content here to ensure the minimum length requirement is met
                    for the document loader to accept this as valid content.</p>
                </article>
            </body>
            </html>
        """
        mock_get.return_value = mock_response

        doc = load_webpage("https://example.com/article")

        assert doc.title == "Test Article"
        assert len(doc.raw_text) > 50
        assert doc.content_hash
        assert doc.url == "https://example.com/article"

    @patch("app.rag.document_loader.requests.get")
    def test_404_raises_error(self, mock_get):
        mock_response = MagicMock()
        mock_response.ok = False
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        with pytest.raises(DocumentLoadError, match="404"):
            load_webpage("https://example.com/missing")

    @patch("app.rag.document_loader.requests.get")
    def test_403_raises_error(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 403
        mock_get.return_value = mock_response

        with pytest.raises(DocumentLoadError, match="403"):
            load_webpage("https://example.com/protected")

    @patch("app.rag.document_loader.requests.get")
    def test_connection_error_raises(self, mock_get):
        import requests as req_lib
        mock_get.side_effect = req_lib.exceptions.ConnectionError("refused")

        with pytest.raises(DocumentLoadError):
            load_webpage("https://example.com")
