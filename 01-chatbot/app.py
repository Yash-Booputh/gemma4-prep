"""
Project 01 — Chatbot
====================
MODEL:   gemma4:e4b  (streaming text chat)
PURPOSE: The foundation project. A clean streaming chat UI that every other
         project in this repo reuses. Learn this pattern once.
RUN:     python app.py    ->    open the local URL it prints

This is intentionally small — it shows the core loop:
    user message  ->  Gemma (streaming)  ->  live reply in the UI
"""
import os
import sys

# Let this file import the shared/ package that lives one folder up.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gradio as gr
from shared.gemma_client import stream_chat, is_ready, DEFAULT_MODEL

# A system prompt gives the bot a personality / guardrails. Tweak freely.
SYSTEM_PROMPT = (
    "You are a helpful, concise assistant built on Gemma 4. "
    "Answer clearly. If you are unsure, say so."
)


def respond(message, history):
    """Called by Gradio on each user message.

    `history` arrives as a list of {'role', 'content'} dicts (type='messages').
    We prepend our system prompt, add the new user turn, then stream Gemma's reply.
    Yielding progressively longer strings makes the text appear as it's generated.
    """
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += history
    messages.append({"role": "user", "content": message})

    partial = ""
    for token in stream_chat(messages):
        partial += token
        yield partial


with gr.Blocks(title="Gemma 4 Chatbot") as demo:
    gr.Markdown(f"# 💬 Gemma 4 Chatbot\nRunning **{DEFAULT_MODEL}** locally via Ollama.")
    gr.ChatInterface(
        fn=respond,
        type="messages",
        examples=[
            "Explain what an open-weight model is, simply.",
            "Give me 3 hackathon project ideas for Mauritius.",
            "Write a haiku about the ocean.",
        ],
    )


if __name__ == "__main__":
    ok, msg = is_ready()
    print(msg)
    if not ok:
        print("\n⚠️  Fix the above before the UI will work.\n")
    demo.launch()
