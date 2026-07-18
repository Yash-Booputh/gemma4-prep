"""
Project 02 — Vision / Image Recognition
=======================================
MODEL:   gemma4:e4b (default; supports image input) — upgrade to gemma4:12b for
         stronger vision by setting  GEMMA_MODEL=gemma4:12b
PURPOSE: Feed Gemma an image and it describes it, classifies it, reads text (OCR),
         or answers any question about it. Multimodal input in action.
RUN:     python app.py

Core idea: Gemma 4 is multimodal — it *sees* images. We pass the uploaded image
straight to the same shared client the chatbot uses, just with an `images=[...]`.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gradio as gr
from shared.gemma_client import ask, is_ready, DEFAULT_MODEL

DEFAULT_QUESTION = "Describe this image in detail. What do you see?"


def analyze(image_path, question):
    """Send the image (+ optional question) to Gemma and return its answer."""
    if not image_path:
        return "⚠️ Please upload an image first."
    prompt = (question or "").strip() or DEFAULT_QUESTION
    try:
        return ask(prompt, images=[image_path])
    except Exception as e:
        return f"Error talking to Gemma: {e}\n\nTip: if vision fails on e4b, try the 12b model:\n  set GEMMA_MODEL=gemma4:12b"


with gr.Blocks(title="Gemma 4 Vision") as demo:
    gr.Markdown(f"# 👁️ Gemma 4 Vision\nUpload an image, ask anything about it. Running **{DEFAULT_MODEL}** locally.")
    with gr.Row():
        with gr.Column():
            image_in = gr.Image(type="filepath", label="Image")
            question_in = gr.Textbox(
                label="Ask about the image (optional)",
                placeholder="e.g. What is this? / Read the text / Is the coral healthy?",
            )
            go = gr.Button("Analyze", variant="primary")
        answer_out = gr.Textbox(label="Gemma's answer", lines=14)
    go.click(analyze, inputs=[image_in, question_in], outputs=answer_out)
    gr.Markdown(
        "**Try:** describe a photo · identify an object/animal/plant · read a receipt or sign (OCR) · "
        "assess a scene (e.g. reef health, pollution, crop disease)."
    )


if __name__ == "__main__":
    ok, msg = is_ready()
    print(msg)
    demo.launch()
