import pytest

from src.claims_agent import ClaimsAgent


def fake_run_agent(question, messages):
    messages.append({"role": "user", "content": question})
    return "Fake answer"


@pytest.fixture(autouse=True)
def use_fake_agent(monkeypatch):
    monkeypatch.setattr("src.claims_agent.run_agent", fake_run_agent)


def test_agent_remembers_after_restart(tmp_path):
    path = tmp_path / "chat.json"
    first = ClaimsAgent(path)
    first.ask("Is C103 open?")

    second = ClaimsAgent(path)
    assert second.chat == first.chat


def test_reset_clears_memory_and_file(tmp_path):
    path = tmp_path / "chat.json"
    first = ClaimsAgent(path)
    first.ask("Is C103 open?")

    first.reset()

    assert first.chat == []  # memory is empty
    assert ClaimsAgent(path).chat == []  # file is empty too
