# 05 — Agent (tool use) 🤖

| | |
|---|---|
| **Model** | `gemma4:e4b` (or `gemma4:12b`) with Ollama function-calling |
| **Gemma capability** | Agentic reasoning + tool calling (Gemma 4's headline skill) |
| **Stack** | Python · Ollama · Gradio · ddgs |
| **Purpose** | Gemma decides to call tools, reads results, then answers. |

## What it does

Instead of guessing, Gemma **calls tools** when it needs to:

- 🧮 **calculator** — real arithmetic (no LLM math mistakes)
- 🕐 **get_current_time** — the actual current date/time
- 🔎 **web_search** — live info from DuckDuckGo (no API key)

You'll see a small `🔧 tools used: ...` trace under answers so it's clear what happened.

## Run it

```bash
pip install -r requirements.txt
cd 05-agent
python app.py
```

## Why this matters at a Gemma hackathon

Gemma 4 was **built for agents** — it scores ~86% on agentic benchmarks vs ~7% for
Gemma 3 (a ~13x jump). An agent that visibly *uses tools* is the most on-brand thing
you can demo at a Gemma event.

## The tool-calling loop

```
user question
   → Gemma: "call web_search('Gemma 4 news')"
   → we run the tool, return results
   → Gemma reads them → final answer
```

Add your own tool by writing a function and adding it to `TOOL_FUNCS` + `TOOLS` in `app.py`.

## Note

If native function-calling misbehaves on your Ollama build, the fallback is a
prompt-based ReAct loop (ask Gemma to emit JSON tool calls and parse them). The
current code uses Ollama's native `tools=` API, which Gemma 4 supports.
