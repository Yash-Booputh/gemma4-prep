# 🌅 Overnight Setup Report

Everything's installed, tested, and pushed to GitHub while you slept. Here's exactly
where things stand and how to run each project. **Read this first.**

## TL;DR

- ✅ **Ollama + Gemma 4 (`gemma4:e4b`, 9.6 GB) installed and working**
- ✅ **All Python dependencies installed**
- ✅ **4 of 5 projects verified working end-to-end**
- ⚠️ **Vision (project 02) is blocked by an Ollama bug** — code is ready, see below
- ✅ **Everything pushed to GitHub**

## What's installed

| Thing | Status |
|---|---|
| Ollama | ✅ v0.32.1 |
| `gemma4:e4b` model | ✅ 9.6 GB, pulled |
| `nomic-embed-text` (for RAG) | ✅ 274 MB, pulled |
| Whisper `base` (for voice) | ✅ downloaded & cached |
| Python packages | ✅ ollama, gradio, numpy, pypdf, pillow, pyttsx3, faster-whisper, ddgs |
| GitHub CLI + auth | ✅ logged in as Yash-Booputh |

## Project status (tested, not assumed)

| # | Project | Verified test result |
|---|---------|----------------------|
| 01 | **Chatbot** ✅ | Gemma answered a live question through the shared client |
| 02 | **Vision** ⚠️ | Image reaches the encoder but Ollama doesn't inject it — see below |
| 03 | **Voice** ✅ | TTS wrote a WAV; Whisper transcribed it back correctly |
| 04 | **RAG** ✅ | Correctly retrieved the right passage by meaning (score 0.74) |
| 05 | **Agent** ✅ | Gemma correctly called the `calculator` tool with the right args |

## ▶️ How to run any project

```powershell
# From this folder, pick a project and run its app:
cd 01-chatbot        # or 03-voice-assistant, 04-rag-documents, 05-agent
python app.py
# then open the http://127.0.0.1:7860 link it prints
```

Each folder has its own README with details and hackathon ideas.

> **Note:** first launch of any project is slow (~1–2 min) because the 9.6 GB model
> loads into memory (it's bigger than your 6 GB VRAM, so part sits in RAM). After that
> it's quick. **Close Chrome/heavy apps before demos** so RAM isn't tight.

## ⚠️ The one issue: Vision (project 02)

**Symptom:** you upload an image and Gemma says "no image was provided."

**Diagnosis (confirmed):** Ollama 0.32.1's `gemma4` vision renderer is buggy. The
server log shows the image *is* decoded (`image decoded (batch 1/1) in 45 ms`), but the
image tokens never get injected into the prompt. I tested every input format (file path,
raw bytes, base64), the raw REST API, and a rebuilt chat template — all hit the same
upstream bug. No newer Ollama is available via winget yet.

**This is NOT a bug in our code** — the code is correct and will work as soon as Ollama
fixes it.

**Your options (see `02-vision-recognition/README.md`):**
1. Run `winget upgrade Ollama.Ollama` periodically; re-test when a new build lands.
2. For vision *now*, use Hugging Face `transformers` instead of Ollama (heavier; best on
   Colab/Kaggle). Steps are in the project README.

## What I'd suggest doing first when you wake up

1. `cd 01-chatbot && python app.py` — see Gemma running locally in ~1 min. 🎉
2. Try `05-agent` — watch it actually call tools (very on-brand for a Gemma event).
3. Try `04-rag-documents` — drop in any PDF and ask questions.
4. Then we can pick your **actual hackathon idea** and turn the best-fit block into it.

## Repo

Pushed to GitHub: **https://github.com/Yash-Booputh/gemma4-prep**
(local + remote are identical and tidy — same folder structure everywhere.)
