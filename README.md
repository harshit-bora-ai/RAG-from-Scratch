# RAG-from-Scratch
A question-answering chatbot for a company handbook, built in Python without LangChain or a vector database. It finds the most relevant sections of the handbook using embeddings and cosine similarity, then answers only from that content, cites the source file, and says so when the answer is not available.
# Handbook Assistant

A work-in-progress project for answering questions from company handbook files.

## Done so far
- Load `.md`, `.txt` and `.pdf` files from `docs/`
- Split them into overlapping chunks

## Planned
- Embeddings, search index and LLM answers

## Run
```bash
pip install -r requirements.txt
python loader.py
python chunker.py
```
