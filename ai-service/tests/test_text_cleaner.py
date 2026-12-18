"""Tests for the text cleaner."""

import pytest
from app.rag.text_cleaner import clean_text


class TestCleanText:
    def test_empty_input_returns_empty(self):
        assert clean_text("") == ""

    def test_removes_control_characters(self):
        text = "Hello\x00World\x01Test"
        result = clean_text(text)
        assert "\x00" not in result
        assert "\x01" not in result
        assert "Hello" in result

    def test_replaces_urls(self):
        text = "Visit https://example.com/page for more info about this topic here"
        result = clean_text(text)
        assert "https://example.com/page" not in result
        assert "[URL]" in result

    def test_replaces_emails(self):
        text = "Contact us at support@example.com for help with your account"
        result = clean_text(text)
        assert "support@example.com" not in result
        assert "[EMAIL]" in result

    def test_collapses_repeated_dashes(self):
        text = "Title\n---------\nContent here with enough words"
        result = clean_text(text)
        assert "---------" not in result

    def test_normalises_whitespace(self):
        text = "Hello    World   test   content   here"
        result = clean_text(text)
        assert "  " not in result

    def test_removes_lines_without_word_chars(self):
        text = "Real content line here\n...\n---\nMore real content here"
        result = clean_text(text)
        lines = result.split("\n")
        for line in lines:
            if line.strip():
                import re
                assert len(re.findall(r"\w", line)) >= 3

    def test_preserves_real_content(self):
        text = "This is an important article about artificial intelligence and machine learning."
        result = clean_text(text)
        assert "artificial intelligence" in result
        assert "machine learning" in result
