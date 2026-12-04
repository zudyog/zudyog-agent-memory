"""Tests the loop logic with a fake model, so no Ollama is needed."""
from types import SimpleNamespace as NS

import agent
from agent import run_agent


def call(name, **args):
    return NS(function=NS(name=name, arguments=args))


def reply(content=None, calls=None):
    return NS(message=NS(content=content, tool_calls=calls or []))


def fake_model(*replies):
    it = iter(replies)
    return lambda **kw: next(it)


def test_two_tool_calls_then_answer(monkeypatch):
    monkeypatch.setitem(agent.AVAILABLE, "get_weather", lambda city: f"{city}: 31 C")
    chat_fn = fake_model(
        reply(calls=[call("get_weather", city="Goa")]),
        reply(calls=[call("c_to_f", celsius=31)]),
        reply("87.8 F"),
    )
    logs = []
    assert run_agent("q", chat_fn=chat_fn, log=logs.append) == "87.8 F"
    assert logs == ["tool: get_weather({'city': 'Goa'}) -> Goa: 31 C", "tool: c_to_f({'celsius': 31}) -> 87.8"]


def test_unknown_tool_is_reported_not_crashed():
    chat_fn = fake_model(reply(calls=[call("fly_to_moon")]), reply("sorry"))
    logs = []
    assert run_agent("q", chat_fn=chat_fn, log=logs.append) == "sorry"
    assert "Unknown tool: fly_to_moon" in logs[0]


def test_runaway_loop_stops():
    chat_fn = lambda **kw: reply(calls=[call("c_to_f", celsius=1)])
    assert run_agent("q", chat_fn=chat_fn, log=lambda s: None) == "Stopped: too many steps."


def test_repeated_call_is_not_run_again(monkeypatch):
    runs = []
    monkeypatch.setitem(agent.AVAILABLE, "get_weather", lambda city: runs.append(city) or "Pune: 31 C")
    chat_fn = fake_model(reply(calls=[call("get_weather", city="Pune")]), reply(calls=[call("get_weather", city="Pune")]), reply("31 C"))
    logs = []
    assert run_agent("q", chat_fn=chat_fn, log=logs.append) == "31 C"
    assert runs == ["Pune"]
    assert logs[1].endswith("You already called this. Use this result: Pune: 31 C")
