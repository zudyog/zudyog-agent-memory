"""A tool-calling agent on your own computer, using Ollama (no API key)."""
import json
import sys

from ollama import chat

from tools import AVAILABLE, TOOLS

DEFAULT_MODEL = "qwen3"
DEFAULT_QUESTION = "What is the temperature in Pune right now, in Fahrenheit?"
MAX_STEPS = 6  # stop a runaway loop


def run_agent(question, model=DEFAULT_MODEL, chat_fn=chat, log=print, history=None):
    # history: earlier questions and answers, so the model can understand a follow-up like "and in Mumbai?"
    messages = list(history or []) + [{"role": "user", "content": question}]
    results = {}  # (tool name, arguments) -> result
    for _ in range(MAX_STEPS):
        response = chat_fn(model=model, messages=messages, tools=TOOLS)
        messages.append(response.message)
        if not response.message.tool_calls:
            return response.message.content  # no tool call left: this is the answer
        for call in response.message.tool_calls:
            name, args = call.function.name, call.function.arguments
            key = (name, json.dumps(args, sort_keys=True))
            if key in results:  # same tool, same input: do not run it again
                result = f"You already called this. Use this result: {results[key]}"
            elif name in AVAILABLE:
                result = results[key] = AVAILABLE[name](**args)
            else:
                result = f"Unknown tool: {name}"
            log(f"tool: {name}({args}) -> {result}")
            messages.append({"role": "tool", "tool_name": name, "content": str(result)})
    return "Stopped: too many steps."


if __name__ == "__main__":
    model = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODEL
    question = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_QUESTION
    print("answer:", run_agent(question, model))
