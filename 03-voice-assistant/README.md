# 03 — Voice Assistant 🎙️

| | |
|---|---|
| **Models** | Whisper (STT) → `gemma4:e4b` (brain) → pyttsx3 (TTS) |
| **Gemma capability** | The reasoning core of a full voice loop |
| **Stack** | Python · Ollama · Gradio · faster-whisper · pyttsx3 |
| **Purpose** | Talk to it out loud; it thinks with Gemma and talks back. |

## What it does

The full **speech → understand → speak** loop, all offline:

1. **Whisper** turns your speech into text
2. **Gemma 4** reads it and writes a reply
3. **pyttsx3** speaks the reply aloud (uses your Windows voice — no download, no internet)

This one project folds together your speech-recognition, chatbot, and text-to-speech
ideas into a single impressive demo.

## Run it

```bash
pip install -r requirements.txt
cd 03-voice-assistant
python app.py
```

Open the URL, allow microphone access, record, and hit **Send**.
> First run downloads the Whisper `base` model (~150 MB) automatically.

## Notes & upgrades

- **Whisper size:** `base` is fast. For better accuracy edit `app.py` → `WhisperModel("small")` (or `"medium"`).
- **Nicer voice:** pyttsx3 uses built-in Windows voices. For a more natural voice, swap in
  [Piper](https://github.com/rhasspy/piper) TTS later.
- **Native audio:** Gemma 4 can also take audio *directly*. We use Whisper here because it's
  more reliable for a live demo, but native audio-in is a good stretch experiment.

## Hackathon angle

A **Creole-speaking voice assistant** for low-literacy or hands-free use (fishers at sea,
farmers, elderly care) — works with no internet, which matters on an island.
