"""
Project 03 — Voice Assistant (full speech loop)
===============================================
MODELS:  Whisper (speech-to-text)  ->  gemma4:e4b (brain)  ->  pyttsx3 (text-to-speech)
PURPOSE: Speak to it, it thinks with Gemma, and it talks back. This single project
         combines speech recognition + chatbot + TTS.
RUN:     python app.py    (then allow microphone access in the browser)

Why these pieces:
  - Gemma outputs TEXT only, so we bolt on open tools for the ears and mouth.
  - Whisper (faster-whisper) = rock-solid local speech recognition on your GPU/CPU.
  - pyttsx3 = offline Windows text-to-speech (no download, no internet, no API key).
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gradio as gr
from shared.gemma_client import ask, is_ready, DEFAULT_MODEL

VOICE_SYSTEM = (
    "You are a friendly voice assistant powered by Gemma 4. "
    "Keep replies short, natural and conversational — you are being spoken aloud."
)

# --- Lazy loaders (heavy libs load on first use, not at import) --------------
_whisper = None


def _get_whisper():
    global _whisper
    if _whisper is None:
        from faster_whisper import WhisperModel
        # "base" is a good speed/accuracy balance. CPU int8 keeps the GPU free for Gemma.
        _whisper = WhisperModel("base", device="cpu", compute_type="int8")
    return _whisper


def transcribe(audio_path: str) -> str:
    segments, _info = _get_whisper().transcribe(audio_path)
    return " ".join(seg.text for seg in segments).strip()


def speak(text: str) -> str:
    """Render text to a WAV file with the offline Windows TTS engine."""
    import pyttsx3
    engine = pyttsx3.init()
    engine.setProperty("rate", 175)
    out_path = os.path.join(tempfile.gettempdir(), "gemma_reply.wav")
    engine.save_to_file(text, out_path)
    engine.runAndWait()
    return out_path


def converse(audio_path):
    """Mic clip -> transcript -> Gemma reply -> spoken WAV."""
    if not audio_path:
        return "", "Please record something first.", None
    user_text = transcribe(audio_path)
    if not user_text:
        return "", "I couldn't hear anything — try again.", None
    reply = ask(user_text, system=VOICE_SYSTEM)
    wav = speak(reply)
    return user_text, reply, wav


with gr.Blocks(title="Gemma 4 Voice Assistant") as demo:
    gr.Markdown(f"# 🎙️ Gemma 4 Voice Assistant\nSpeak → Whisper → **{DEFAULT_MODEL}** → spoken reply. All local.")
    mic = gr.Audio(sources=["microphone"], type="filepath", label="Hold to talk, then Send")
    send = gr.Button("Send", variant="primary")
    heard = gr.Textbox(label="You said")
    reply = gr.Textbox(label="Gemma says", lines=4)
    spoken = gr.Audio(label="Spoken reply", autoplay=True)
    send.click(converse, inputs=mic, outputs=[heard, reply, spoken])


if __name__ == "__main__":
    ok, msg = is_ready()
    print(msg)
    print("Note: first run downloads the Whisper 'base' model (~150 MB).")
    demo.launch()
