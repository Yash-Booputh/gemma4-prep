"""
Project 04 — RAG: Chat with your Documents
===========================================
MODELS:  nomic-embed-text (embeddings)  +  gemma4:e4b (answering)
PURPOSE: Upload a PDF and ask questions. Answers are grounded in YOUR document,
         not the model's memory — this is Retrieval-Augmented Generation (RAG).
RUN:     python app.py

How RAG works here (kept deliberately simple & dependency-light):
  1. Read the PDF, split it into overlapping text chunks.
  2. Turn each chunk into a vector (embedding) with nomic-embed-text via Ollama.
  3. On a question, embed it too and find the most similar chunks (cosine similarity).
  4. Hand those chunks to Gemma as context and ask it to answer from them only.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gradio as gr
import numpy as np
import ollama
from pypdf import PdfReader
from shared.gemma_client import ask, is_ready, DEFAULT_MODEL, OLLAMA_HOST

EMBED_MODEL = "nomic-embed-text"
_client = ollama.Client(host=OLLAMA_HOST)

# In-memory store (fine for a hackathon; swap for Chroma/FAISS to scale).
STORE = {"chunks": [], "vectors": None}


def _embed(texts):
    vecs = [_client.embeddings(model=EMBED_MODEL, prompt=t)["embedding"] for t in texts]
    return np.array(vecs, dtype=np.float32)


def _chunk(text, size=180, overlap=30):
    """Split into ~180-word chunks with a little overlap so ideas aren't cut mid-thought."""
    words = text.split()
    chunks, i = [], 0
    while i < len(words):
        chunks.append(" ".join(words[i:i + size]))
        i += size - overlap
    return [c for c in chunks if c.strip()]


def ingest(pdf_file):
    if not pdf_file:
        return "Upload a PDF first."
    try:
        reader = PdfReader(pdf_file)
        text = "\n".join((page.extract_text() or "") for page in reader.pages)
        chunks = _chunk(text)
        if not chunks:
            return "Couldn't extract text — is this a scanned/image-only PDF?"
        STORE["chunks"] = chunks
        STORE["vectors"] = _embed(chunks)
        return f"✅ Ingested {len(reader.pages)} pages into {len(chunks)} chunks. Ask away!"
    except Exception as e:
        return f"Error reading PDF: {e}"


def answer(question):
    if STORE["vectors"] is None:
        return "Please upload and ingest a PDF first."
    if not question.strip():
        return "Ask a question about the document."
    qv = _embed([question])[0]
    mat = STORE["vectors"]
    sims = mat @ qv / (np.linalg.norm(mat, axis=1) * np.linalg.norm(qv) + 1e-8)
    top = np.argsort(sims)[-4:][::-1]                 # 4 most relevant chunks
    context = "\n\n---\n\n".join(STORE["chunks"][i] for i in top)
    prompt = (
        "Answer the question using ONLY the context below. "
        "If the answer isn't in the context, say you don't know.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    return ask(prompt)


with gr.Blocks(title="Gemma 4 RAG") as demo:
    gr.Markdown(f"# 📄 Chat with your Documents (RAG)\nGrounded answers from your PDF, via **{DEFAULT_MODEL}**.")
    with gr.Row():
        pdf = gr.File(label="Upload a PDF", file_types=[".pdf"], type="filepath")
        status = gr.Textbox(label="Status", interactive=False)
    ingest_btn = gr.Button("Ingest document", variant="primary")
    ingest_btn.click(ingest, inputs=pdf, outputs=status)

    gr.Markdown("---")
    question = gr.Textbox(label="Your question", placeholder="What does the document say about...?")
    ask_btn = gr.Button("Ask")
    response = gr.Textbox(label="Answer", lines=10)
    ask_btn.click(answer, inputs=question, outputs=response)


if __name__ == "__main__":
    ok, msg = is_ready()
    print(msg)
    print(f"RAG also needs the embedding model:  ollama pull {EMBED_MODEL}")
    demo.launch()
