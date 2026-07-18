# 01 — Chatbot 💬

| | |
|---|---|
| **Model** | `gemma4:e4b` (text) |
| **Gemma capability** | Text in → text out, streaming |
| **Stack** | Python · Ollama · Gradio |
| **Purpose** | The foundation. A streaming chat UI every other project reuses. |

## What it does

A simple web chat where you talk to Gemma 4 running **entirely on your machine**.
Replies stream in token-by-token (the live "typing" effect). This is the core
loop — `user message → Gemma → streamed reply` — that projects 02–05 build on.

## Run it

```bash
# from the repo root, once:
pip install -r requirements-common.txt
ollama pull gemma4:e4b

# then:
cd 01-chatbot
python app.py
```

Open the URL it prints (usually http://127.0.0.1:7860).

## Try the shared client on its own

```bash
python ../shared/gemma_client.py     # runs a quick "is it working?" self-test
```

## How it works

- **`shared/gemma_client.py`** — talks to the Ollama server (`localhost:11434`).
- **`app.py`** — a Gradio `ChatInterface`. `respond()` streams Gemma's reply.
- **`SYSTEM_PROMPT`** in `app.py` sets the bot's personality — edit it to experiment.

## Next steps / ideas

- Swap `gemma4:e4b` → `gemma4:12b` (set `GEMMA_MODEL`) for stronger answers.
- Add a "thinking mode" toggle.
- Give it a Mauritian persona (Creole greetings, local knowledge).
