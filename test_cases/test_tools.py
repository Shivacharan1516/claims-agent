from src.tools import (
    claims_by_status,
    claim_details,
    run_tool,
    claim_status,
    load_claims,
)


import pytest

SAMPLE_CLAIMS = {
    "C101": {"type": "motor", "amount": 4200, "status": "open"},
    "C102": {"type": "home", "amount": 15000, "status": "open"},
    "C103": {"type": "motor", "amount": 900, "status": "closed"},
}


@pytest.fixture(autouse=True)
def use_sample_claims(monkeypatch):
    monkeypatch.setattr("src.tools.CLAIM_DETAILS", SAMPLE_CLAIMS)


def test_load_claims_skips_bad_rows(tmp_path):
    csv_file = tmp_path / "claims.csv"
    csv_file.write_text(
        "claim_id,type,amount,status\n"
        "C1,motor,100,open\n"
        "C2,home,abc,open\n"
        "C3,motor,300,closed\n",
        encoding="utf-8",
    )

    claims = load_claims(csv_file)

    assert list(claims) == ["C1", "C3"]


def test_load_claims_keeps_first_duplicate(tmp_path):
    csv_file = tmp_path / "claims.csv"
    csv_file.write_text(
        "claim_id,type,amount,status\n" "C1,motor,100,open\n" "C1,motor,200,open\n",
        encoding="utf-8",
    )
    claims = load_claims(csv_file)
    assert claims["C1"]["amount"] == 100  # The first occurrence is kept


def test_load_claims_uses_good_row_after_bad_duplicate(tmp_path):
    csv_file = tmp_path / "claims.csv"
    csv_file.write_text(
        "claim_id,type,amount,status\n" "C1,motor,abc,open\n" "C1,motor,200,open\n",
        encoding="utf-8",
    )
    claims = load_claims(csv_file)
    assert claims["C1"]["amount"] == 200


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


def test_total_amount():
    assert run_tool("total_amount", {"ids": ["C101", "C102"]}) == 19200


def test_total_amount_accepts_lowercase_id():
    assert run_tool("total_amount", {"ids": ["c101", "c102"]}) == 19200


def test_total_amount_ignores_unknown_id():
    assert run_tool("total_amount", {"ids": ["C101", "C999"]}) == 4200


def test_load_claims_skips_unknown_status(tmp_path):
    csv_file = tmp_path / "claims.csv"
    csv_file.write_text(
        "claim_id,type,amount,status\n" "C1,motor,100,open\n" "C2,motor,100,oen\n",
        encoding="utf-8",
    )
    claims = load_claims(csv_file)
    assert list(claims) == ["C1"]


def test_load_claims_stops_when_nothing_is_valid(tmp_path):
    csv_file = tmp_path / "claims.csv"
    csv_file.write_text(
        "claim_id,type,value,status\n" "C1,motor,100,open\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError):
        load_claims(csv_file)
