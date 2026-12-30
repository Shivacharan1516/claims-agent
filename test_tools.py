from tools import claims_by_status, claim_details, run_tool, claim_status

import pytest

SAMPLE_CLAIMS = {
    "C101": {"type": "motor", "amount": 4200, "status": "open"},
    "C102": {"type": "home", "amount": 15000, "status": "open"},
    "C103": {"type": "motor", "amount": 900, "status": "closed"},
}


@pytest.fixture(autouse=True)
def use_sample_claims(monkeypatch):
    monkeypatch.setattr("tools.CLAIM_DETAILS", SAMPLE_CLAIMS)


def test_open_claims():
    # Test the claims_by_status tool with "open" status
    assert claims_by_status("open") == ["C101", "C102"]


def test_closed_claims():
    # Test the claims_by_status tool with "CLOSED" status
    assert claims_by_status("CLOSED") == ["C103"]


def test_unknown_status_returns_empty_list():
    # Test the claims_by_status tool with an unknown status
    assert claims_by_status("unknown") == []


def test_claim_details_accepts_lowercase_id():
    # Test the claim_details tool with a lowercase claim ID
    assert claim_details("c101") == {"type": "motor", "amount": 4200, "status": "open"}


def test_unknown_tool_returns_message():
    # Test the run_tool function with an unknown tool name
    assert "not found" in run_tool("fly", {})


def test_claim_status_unknown_id():
    # Test the claim_status tool with an unknown claim ID
    assert "not found" in claim_status("C999")
