from types import SimpleNamespace
from src.agent import run_agent
from contextlib import asynccontextmanager
import asyncio


def tool_reply(name, args):
    block = SimpleNamespace(type="tool_use", id="t1", name=name, input=args)
    return SimpleNamespace(stop_reason="tool_use", content=[block])


def text_reply(text):
    block = SimpleNamespace(type="text", text=text)
    return SimpleNamespace(stop_reason="end_turn", content=[block])


def fake_client(replies):
    @asynccontextmanager
    async def stream(**kwargs):
        reply = replies.pop(0)

        async def pieces():
            for block in reply.content:
                if block.type == "text":
                    yield block.text

        async def final():
            return reply

        yield SimpleNamespace(text_stream=pieces(), get_final_message=final)

    return SimpleNamespace(messages=SimpleNamespace(stream=stream))


def test_agent_runs_tool_then_answers(monkeypatch):
    replies = [
        tool_reply("claim_status", {"claim_id": "C103"}),
        text_reply("C103 is closed."),
    ]
    monkeypatch.setattr("src.agent.client", fake_client(replies))

    chat = []
    answer = asyncio.run(run_agent("Is C103 closed?", chat))

    assert answer == "C103 is closed."
    assert len(chat) == 4


def test_agent_stops_after_max_steps(monkeypatch):
    replies = [
        tool_reply("claim_status", {"claim_id": "C103"}),  # try 1: asks for a tool
        tool_reply("claim_status", {"claim_id": "C103"}),  # try 2: asks again
    ]
    monkeypatch.setattr("src.agent.client", fake_client(replies))

    chat = []
    answer = asyncio.run(run_agent("Is C103 closed?", chat, max_steps=2))

    assert "Stopped" in answer  # run_agent gave up
