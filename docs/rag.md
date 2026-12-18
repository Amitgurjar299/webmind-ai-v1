# WebMind AI — RAG Pipeline

## What is RAG?

Retrieval-Augmented Generation (RAG) combines vector search with
large language model generation. Instead of asking Claude to
"know" the webpage content, we:

1. Store the webpage as searchable vector chunks
2. When a question arrives, find the most relevant chunks
3. Give Claude those chunks as context
4. Claude answers based only on that context

This gives accurate, grounded answers without hallucination.

## Why RAG Here?

- Claude does not have access to arbitrary webpages in real time
- We cannot send an entire webpage to Claude (token limits, cost)
- RAG lets us extract only the relevant parts
- Sources can be shown to the user for verification

## Pipeline Stages

### 1. Webpage Loading
