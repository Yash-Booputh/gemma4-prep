# 04 — RAG: Chat with your Documents 📄

| | |
|---|---|
| **Models** | `nomic-embed-text` (embeddings) + `gemma4:e4b` (answers) |
| **Gemma capability** | Grounded answering over retrieved context |
| **Stack** | Python · Ollama · Gradio · pypdf · numpy |
| **Purpose** | Upload a PDF, ask questions, get answers grounded in *that* document. |

## What it does

**RAG = Retrieval-Augmented Generation.** Instead of hoping the model "knows" the
answer, we look up the most relevant passages from your document and give them to
Gemma as context. Result: answers grounded in your data, with far less making-things-up.

## Run it

```bash
pip install -r requirements.txt
ollama pull nomic-embed-text      # small (~275 MB) embedding model
cd 04-rag-documents
python app.py
```

Upload a PDF → **Ingest document** → ask questions.

## How it works (4 steps)

1. **Chunk** — split the PDF into ~180-word overlapping pieces
2. **Embed** — turn each chunk into a vector with `nomic-embed-text`
3. **Retrieve** — for your question, find the 4 most similar chunks (cosine similarity)
4. **Answer** — give those chunks to Gemma and ask it to answer *from them only*

The vector store is in-memory (simple + fast for a demo). To scale, swap in
Chroma or FAISS — the retrieval step is the only thing that changes.

## Hackathon angle

Chat with **government forms, fishing regulations, medical leaflets, or disaster-response
guides** — grounded, offline, in plain language. (This is the backbone of the "Ash"
emergency-response idea: RAG over local knowledge packs.)
