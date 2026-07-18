"""
Shared Gemma 4 client — used by every project in this repo.

Why this file exists:
    Every project (chatbot, vision, voice, RAG, agent) needs to send messages to
    Gemma running in Ollama. Rather than rewrite that logic five times, they all
    import from here. Change the model or host in ONE place and everything follows.

Talks to a local Ollama server (default http://localhost:11434).
Requires: `pip install ollama`  and  `ollama pull gemma4:e4b`
"""
from __future__ import annotations

import os
from typing import Iterator

import ollama

# --- Configuration -----------------------------------------------------------
# The model tag Ollama uses. e4b is fast and fits the RTX 4050's 6 GB VRAM while
# still supporting image + audio input. Override per-project with the GEMMA_MODEL
# env var, e.g.  set GEMMA_MODEL=gemma4:12b
DEFAULT_MODEL = os.environ.get("GEMMA_MODEL", "gemma4:e4b")

# Where the Ollama server listens. The default is correct for a local install.
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")

_client = ollama.Client(host=OLLAMA_HOST)


# --- Helpers -----------------------------------------------------------------
def build_messages(prompt, system=None, images=None, history=None):
    """Assemble an Ollama-style message list.

    prompt  : the user's text for this turn.
    system  : optional system prompt (persona / instructions).
    images  : optional list of image file paths OR raw bytes (Gemma reads them).
    history : optional prior [{'role','content'}, ...] turns.
    """
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    if history:
        messages.extend(history)
    user_msg = {"role": "user", "content": prompt}
    if images:
        user_msg["images"] = images  # Ollama accepts paths or bytes here
    messages.append(user_msg)
    return messages


def ask(prompt, system=None, images=None, model=None) -> str:
    """One-shot question -> full answer string. Simplest possible call."""
    messages = build_messages(prompt, system=system, images=images)
    resp = _client.chat(model=model or DEFAULT_MODEL, messages=messages)
    return resp["message"]["content"]


def stream_chat(messages, model=None) -> Iterator[str]:
    """Stream a reply token-by-token given a full message list.

    Yields text chunks as they arrive — use this to show a live 'typing' effect.
    """
    for chunk in _client.chat(model=model or DEFAULT_MODEL, messages=messages, stream=True):
        yield chunk["message"]["content"]


def is_ready(model=None) -> tuple[bool, str]:
    """Health check: is Ollama up and is the model pulled?

    Returns (ok, message). Handy for a friendly error instead of a stack trace.
    """
    model = model or DEFAULT_MODEL
    try:
        available = [m["model"] for m in _client.list()["models"]]
    except Exception as e:  # Ollama server not running / not installed
        return False, f"Can't reach Ollama at {OLLAMA_HOST}. Is it installed and running? ({e})"
    if model not in available and model.split(":")[0] not in [a.split(":")[0] for a in available]:
        return False, f"Model '{model}' not found. Run:  ollama pull {model}"
    return True, f"Ready - using {model} on {OLLAMA_HOST}"


if __name__ == "__main__":
    # Quick self-test:  python shared/gemma_client.py
    ok, msg = is_ready()
    print(msg)
    if ok:
        print("\nAsking Gemma a test question...\n")
        print(ask("In one sentence, what is Mauritius famous for?"))
