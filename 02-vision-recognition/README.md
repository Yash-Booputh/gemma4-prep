# 02 — Vision / Image Recognition 👁️

| | |
|---|---|
| **Model** | `gemma4:e4b` (default) · `gemma4:12b` (stronger vision) |
| **Gemma capability** | Image input → text out (multimodal) |
| **Stack** | Python · Ollama · Gradio |
| **Purpose** | Upload an image; Gemma describes / classifies / reads / reasons about it. |
| **Status** | ⚠️ Code ready — blocked by an Ollama 0.32.1 vision bug (see below) |

## ⚠️ Known issue (read this first)

On this machine's **Ollama 0.32.1**, image input is **not working** even though
`gemma4:e4b` declares a `vision` capability. We verified with the server log:

```
decoding image batch 1/1, n_tokens_batch = 49
image decoded (batch 1/1) in 45 ms
```

The image IS sent to the vision encoder and decoded — but Ollama's `gemma4` renderer
doesn't inject the resulting image tokens into the prompt, so the model replies
"no image was provided." We confirmed this across the Python client (path, bytes,
base64), the raw REST API, and a rebuilt chat template. It's an **upstream Ollama
bug**, not a bug in this code.

**Fixes to try (in order):**
1. **Update Ollama** when a newer build lands: `winget upgrade Ollama.Ollama`, then re-run. This code should then work unchanged.
2. **Use Hugging Face `transformers` instead of Ollama** for this one project — loads the
   same Gemma 4 weights with working vision. Heavier (needs `torch` + the HF weights),
   but bypasses Ollama entirely. See "transformers fallback" below.

The rest of the repo (chatbot, voice, RAG, agent) is unaffected and works today.

## transformers fallback (when you want vision working now)

```bash
pip install transformers torch pillow accelerate
# then load google/gemma-4-e4b-it with AutoProcessor + image input.
# Note: needs ~9 GB weights + quantization to fit 6 GB VRAM — do this on Colab/Kaggle
# if it's tight locally.
```

## What it does

Drop in any image and ask a question (or leave it blank for a full description).
Gemma 4 *sees* the image and answers in text. Great for: object & scene recognition,
OCR (reading text in photos), and domain judgement like "is this coral bleached?".

## Run it

```bash
pip install -r requirements.txt
ollama pull gemma4:e4b        # already have this from project 01
cd 02-vision-recognition
python app.py
```

## Upgrade to sharper vision

`e4b` handles images, but `12b` is noticeably better at detail and OCR:

```bash
ollama pull gemma4:12b
set GEMMA_MODEL=gemma4:12b    # Windows (PowerShell: $env:GEMMA_MODEL="gemma4:12b")
python app.py
```

## Hackathon angles (Blue Mauritius)

- **Coral / reef health** from a diver's photo
- **Beach pollution** — spot & classify plastic waste
- **Crop / plant disease** for farmers
- **Fish species ID** for small fisheries
