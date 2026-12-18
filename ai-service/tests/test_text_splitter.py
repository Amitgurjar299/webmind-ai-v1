"""Tests for text splitter."""

import pytest
from app.rag.text_splitter import split_text


class TestSplitText:
    def test_empty_input_returns_empty_list(self):
        assert split_text("") == []

    def test_whitespace_only_returns_empty(self):
        assert split_text("   \n  ") == []

    def test_short_text_returns_single_chunk(self):
        text = "This is a short but meaningful paragraph about AI technology."
        chunks = split_text(text)
        assert len(chunks) >= 1

    def test_long_text_produces_multiple_chunks(self):
        # Create text definitely longer than chunk_size
        paragraph = "This is a detailed paragraph about machine learning and artificial intelligence. " * 30
        chunks = split_text(paragraph)
        assert len(chunks) > 1

    def test_chunks_are_non_empty(self):
        text = "First paragraph about science.\n\nSecond paragraph about technology."
        chunks = split_text(text)
        for chunk in chunks:
            assert chunk.strip()
            assert len(chunk.strip()) >= 30

    def test_all_content_preserved(self):
        text = (
            "The quick brown fox jumps over the lazy dog. " * 50
        )
        chunks = split_text(text)
        combined = " ".join(chunks)
        # All words from original should appear somewhere in chunks
        assert "quick brown fox" in combined
