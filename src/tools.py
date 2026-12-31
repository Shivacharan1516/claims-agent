import csv
from pathlib import Path
from pydantic import ValidationError
from src.models import Claim
import logging
from src.timing import timed

logger = logging.getLogger(__name__)


def load_claims(path):
    claims = {}
    with open(path, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            claim_id = row["claim_id"]
            if claim_id in claims:
                logger.warning("Skipped duplicate claim %s", claim_id)
                continue
            try:
                claim = Claim.model_validate(row)
                claims[claim_id] = claim.model_dump(exclude={"claim_id"})
            except ValidationError as e:
                logger.warning("Skipped bad row %s: %s", claim_id, e)
    if not claims:
        raise ValueError(f"No valid claims found in {path}")
    return claims


CLAIM_DETAILS = load_claims(Path(__file__).parent / "claims.csv")


@timed
def claim_details(claim_id: str) -> dict | str:
    """
    Retrieve claim details for a given claim ID.

    Args:
        claim_id (str): The ID of the claim."""

    claim_id = claim_id.upper()
    if claim_id not in CLAIM_DETAILS:
        return f"Claim ID {claim_id} not found."
    else:
        return CLAIM_DETAILS[claim_id]


@timed
def claim_status(claim_id: str) -> str:
    """
    Retrieve claim status for a given claim ID.

    Args:
        claim_id (str): The ID of the claim."""

    claim_id = claim_id.upper()
    if claim_id not in CLAIM_DETAILS:
        return f"Claim ID {claim_id} not found."
    else:
        return CLAIM_DETAILS[claim_id]["status"]


@timed
def claims_by_status(status: str) -> list[str]:
    """
    Retrieve a list of claim IDs based on their status.

    Args:
        status (str): The status of the claims to retrieve."""

    status = status.lower()
    matching_claims = [
        claim_id
        for claim_id, details in CLAIM_DETAILS.items()
        if details["status"].lower() == status
    ]
    return matching_claims


@timed
def total_amount(ids: list[str]) -> int:
    """
    Calculate the total amount for a list of claim IDs.

    Args:
        ids (list[str]): A list of claim IDs."""
    return sum(
        CLAIM_DETAILS[claim_id.upper()]["amount"]
        for claim_id in ids
        if claim_id.upper() in CLAIM_DETAILS
    )


TOOLS = {
    "claims_by_status": claims_by_status,
    "claim_status": claim_status,
    "claim_details": claim_details,
    "total_amount": total_amount,
}


def run_tool(name, args):
    """
    Run a tool by name with the provided arguments.

    Args:
        name (str): The name of the tool to run.
        args (dict): A dictionary of arguments to pass to the tool.

    Returns:
        The result of the tool execution or an error message if the tool is not found.
    """
    if name not in TOOLS:
        return f"Tool '{name}' not found."
    else:
        try:
            return TOOLS[name](**args)
        except Exception as e:
            return f"Error running tool '{name}': {str(e)}"
