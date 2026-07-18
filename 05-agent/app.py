"""
Project 05 — Agent (tool use)
=============================
MODEL:   gemma4:e4b (or 12b) with Ollama function-calling
PURPOSE: Gemma doesn't just chat — it decides to CALL TOOLS (calculator, clock,
         web search), reads the results, and answers. This is Gemma 4's headline
         "agentic" capability (it scores ~13x higher than Gemma 3 on tool tasks).
RUN:     python app.py

The loop:
  user asks -> Gemma may request a tool -> we run it -> feed the result back ->
  Gemma answers (repeat up to a few steps).
"""
import ast
import operator as _op
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gradio as gr
import ollama
from shared.gemma_client import DEFAULT_MODEL, OLLAMA_HOST, is_ready

_client = ollama.Client(host=OLLAMA_HOST)


# --- The tools ---------------------------------------------------------------
_ALLOWED_OPS = {
    ast.Add: _op.add, ast.Sub: _op.sub, ast.Mult: _op.mul, ast.Div: _op.truediv,
    ast.Pow: _op.pow, ast.Mod: _op.mod, ast.USub: _op.neg, ast.FloorDiv: _op.floordiv,
}


def _safe_eval(node):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.BinOp):
        return _ALLOWED_OPS[type(node.op)](_safe_eval(node.left), _safe_eval(node.right))
    if isinstance(node, ast.UnaryOp):
        return _ALLOWED_OPS[type(node.op)](_safe_eval(node.operand))
    raise ValueError("unsupported expression")


def calculator(expression: str) -> str:
    """Evaluate a basic math expression safely (no arbitrary code)."""
    try:
        return str(_safe_eval(ast.parse(expression, mode="eval").body))
    except Exception as e:
        return f"calc error: {e}"


def get_current_time() -> str:
    """Return the current local date and time."""
    return datetime.now().strftime("%A %d %B %Y, %H:%M:%S")


def web_search(query: str) -> str:
    """Search the web (DuckDuckGo, no API key). Degrades gracefully if offline."""
    try:
        try:
            from ddgs import DDGS            # newer package name
        except ImportError:
            from duckduckgo_search import DDGS  # older name
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
        if not results:
            return "No results found."
        return "\n".join(f"- {r.get('title','')}: {r.get('body','')}" for r in results)
    except Exception as e:
        return f"Search unavailable ({e})."


TOOL_FUNCS = {
    "calculator": calculator,
    "get_current_time": get_current_time,
    "web_search": web_search,
}

TOOLS = [
    {"type": "function", "function": {
        "name": "calculator", "description": "Evaluate a math expression like '3*(4+2)'.",
        "parameters": {"type": "object", "properties": {
            "expression": {"type": "string", "description": "the math expression"}},
            "required": ["expression"]}}},
    {"type": "function", "function": {
        "name": "get_current_time", "description": "Get the current date and time.",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {
        "name": "web_search", "description": "Search the web for current information.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string", "description": "the search query"}},
            "required": ["query"]}}},
]

SYSTEM = (
    "You are a capable assistant. When a question needs math, the current time, or fresh "
    "information from the web, call the appropriate tool rather than guessing. "
    "After using tools, give a clear final answer."
)


def agent_chat(message, history):
    """Run the tool-calling loop and return the final answer (with a trace)."""
    messages = [{"role": "system", "content": SYSTEM}]
    messages += history
    messages.append({"role": "user", "content": message})

    trace = []
    for _step in range(5):  # cap steps so it can't loop forever
        resp = _client.chat(model=DEFAULT_MODEL, messages=messages, tools=TOOLS)
        msg = resp["message"]
        messages.append(msg)
        tool_calls = msg.get("tool_calls")
        if not tool_calls:
            final = msg.get("content", "")
            if trace:
                final += "\n\n_🔧 tools used: " + ", ".join(trace) + "_"
            return final
        for call in tool_calls:
            name = call["function"]["name"]
            args = call["function"].get("arguments", {}) or {}
            result = TOOL_FUNCS.get(name, lambda **_: "unknown tool")(**args)
            trace.append(f"{name}({args})")
            messages.append({"role": "tool", "content": str(result), "tool_name": name})
    return "Stopped after several tool steps without a final answer."


with gr.Blocks(title="Gemma 4 Agent") as demo:
    gr.Markdown(
        f"# 🤖 Gemma 4 Agent (tool use)\nRunning **{DEFAULT_MODEL}**. "
        "It can use a **calculator**, check the **time**, and **search the web**."
    )
    gr.ChatInterface(
        fn=agent_chat,
        type="messages",
        examples=[
            "What is 1234 * 5678?",
            "What time is it right now?",
            "Search the web: latest news about Gemma 4",
        ],
    )


if __name__ == "__main__":
    ok, msg = is_ready()
    print(msg)
    demo.launch()
