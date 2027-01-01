import pytest
import anthropic
from src.claims_agent import ClaimsAgent, AgentUnavailable
import asyncio


async def fake_run_agent(question, messages):
    messages.append({"role": "user", "content": question})
    yield "Fake answer"


@pytest.fixture(autouse=True)
def use_fake_agent(monkeypatch):
    monkeypatch.setattr("src.claims_agent.stream_agent", fake_run_agent)


def test_agent_remembers_after_restart(tmp_path):
    path = tmp_path / "chat.json"
    first = ClaimsAgent(path)
    asyncio.run(first.ask("Is C103 open?"))

    second = ClaimsAgent(path)
    assert second.chat == first.chat


def test_reset_clears_memory_and_file(tmp_path):
    path = tmp_path / "chat.json"
    first = ClaimsAgent(path)
    asyncio.run(first.ask("Is C103 open?"))

    first.reset()

    assert first.chat == []  # memory is empty
    assert ClaimsAgent(path).chat == []  # file is empty too


def test_api_failure_raises_and_keeps_chat_clean(tmp_path, monkeypatch):
    def failing_run_agent(question, messages):
        messages.append({"role": "user", "content": question})
        raise anthropic.APIConnectionError(request=None)

    monkeypatch.setattr("src.claims_agent.stream_agent", failing_run_agent)
    agent = ClaimsAgent(tmp_path / "chat.json")

    with pytest.raises(AgentUnavailable):
        asyncio.run(agent.ask("Is C103 open?"))

    assert agent.chat == []


def test_stream_gives_pieces_and_ask_joins_them(tmp_path, monkeypatch):
    async def fake(question, messages):
        yield "C103 "
        yield "is closed."

    monkeypatch.setattr("src.claims_agent.stream_agent", fake)
    agent = ClaimsAgent(tmp_path / "chat.json")

    async def collect():
        return [text async for text in agent.stream("Is C103 open?")]

    assert asyncio.run(collect()) == ["C103 ", "is closed."]
    assert asyncio.run(agent.ask("Is C103 open?")) == "C103 is closed."
