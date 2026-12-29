CLAIM_DETAILS = {
    "C101": {"type": "motor", "amount": 4200, "status": "open"},
    "C102": {"type": "home", "amount": 15000, "status": "open"},
    "C103": {"type": "motor", "amount": 900, "status": "closed"},
}


def claim_details(claim_id: str) -> str:
    """
    Retrieve claim details for a given claim ID.

    Args:
        claim_id (str): The ID of the claim."""

    claim_id = claim_id.upper()
    if claim_id not in CLAIM_DETAILS:
        return f"Claim ID {claim_id} not found."
    else:
        return CLAIM_DETAILS[claim_id]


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


TOOLS = {
    "claims_by_status": claims_by_status,
    "claim_status": claim_status,
    "claim_details": claim_details,
}


def run_tool(name, args):
    """
    Run a tool by name with the provided arguments.

    Args:
        name (str): The name of the tool to run.
        args (list): A list of arguments to pass to the tool.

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
