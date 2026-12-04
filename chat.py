"""A chat with the agent that remembers earlier questions, and keeps the conversation in chat.json."""
import json
import sys
from pathlib import Path

from agent import DEFAULT_MODEL, run_agent

HISTORY_FILE = Path("chat.json")


def load_history(path=HISTORY_FILE, show=print):
    if not path.exists():
        return []  # first run: nothing to remember yet
    try:
        history = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(history, list) and all(m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str) for m in history)
        return history
    except (ValueError, AssertionError, AttributeError):  # not JSON, or not a list of messages
        show(f"{path} is damaged, so we start a new chat. Delete the file to remove this message.")
        return []


def save_history(history, path=HISTORY_FILE):
    path.write_text(json.dumps(history, indent=2, ensure_ascii=False), encoding="utf-8")


def chat_loop(model=DEFAULT_MODEL, ask=input, show=print, path=HISTORY_FILE, **agent_args):
    history = load_history(path, show)
    show(f"Remembering {len(history) // 2} earlier question(s). Type a question, or 'quit'.")
    while True:
        question = ask("you: ").strip()
        if question in ("", "quit"):
            return
        answer = run_agent(question, model, history=history, **agent_args)
        history += [{"role": "user", "content": question}, {"role": "assistant", "content": answer}]
        save_history(history, path)  # saved after every answer, so closing the program loses nothing
        show("agent:", answer)


if __name__ == "__main__":
    chat_loop(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MODEL)
