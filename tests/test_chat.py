"""Tests the memory with a fake model, so no Ollama is needed."""
from types import SimpleNamespace as NS

from agent import run_agent
from chat import chat_loop, load_history


def reply(content):
    return NS(message=NS(content=content, tool_calls=[]))


def test_follow_up_sees_the_earlier_conversation():
    seen = []

    def chat_fn(**kw):
        seen.append(list(kw["messages"]))
        return reply("ok")

    history = [{"role": "user", "content": "Pune in F?"}, {"role": "assistant", "content": "84 F"}]
    run_agent("and in Mumbai?", chat_fn=chat_fn, history=history)
    assert [m["content"] for m in seen[0]] == ["Pune in F?", "84 F", "and in Mumbai?"]
    assert len(history) == 2  # run_agent does not change the list you pass in


def test_chat_remembers_between_questions_and_between_runs(tmp_path):
    path, shown, seen = tmp_path / "chat.json", [], []
    questions = iter(["first", "second", "quit"])

    def chat_fn(**kw):
        seen.append(len(kw["messages"]))
        return reply(f"answer {len(seen)}")

    chat_loop(ask=lambda _: next(questions), show=lambda *a: shown.append(a), path=path, chat_fn=chat_fn, log=lambda _: None)
    assert seen == [1, 3]  # the second question arrives with the first question and answer
    assert [m["content"] for m in load_history(path)] == ["first", "answer 1", "second", "answer 2"]
    questions = iter(["third", "quit"])  # a new run starts from the saved file
    chat_loop(ask=lambda _: next(questions), show=lambda *a: None, path=path, chat_fn=chat_fn, log=lambda _: None)
    assert seen[-1] == 5


def test_damaged_or_wrong_file_starts_a_new_chat(tmp_path):
    shown = []
    for text in ("{ not json", '{"a": 1}', '[{"role": "user"}]'):
        path = tmp_path / "chat.json"
        path.write_text(text)
        assert load_history(path, shown.append) == []
    assert len(shown) == 3 and "damaged" in shown[0]


def test_non_english_text_is_saved_readable(tmp_path):
    path = tmp_path / "chat.json"
    questions = iter(["पुणे में तापमान? 30°C", "quit"])
    chat_loop(ask=lambda _: next(questions), show=lambda *a: None, path=path, chat_fn=lambda **kw: reply("ठीक है"), log=lambda _: None)
    text = path.read_text(encoding="utf-8")
    assert "पुणे" in text and "°C" in text and "\\u" not in text
    assert load_history(path)[0]["content"] == "पुणे में तापमान? 30°C"
