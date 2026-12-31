import anthropic
from config import ANTHROPIC_API_KEY, MODEL
from src.tools import run_tool

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY, max_retries=4)

SYSTEM = """You are a claims assistant for an insurance company.
- Use only facts returned by the tools. Never guess.
- If a claim is not found, ask the customer to check the ID.
- Only answer questions about insurance claims. For anything else, politely say you can't help and offer to look up a claim.
- Answer should not be more than 5 sentences
- Claim data can change at any time. For every question about claims, call the tools again, even if the answer appears earlier in the conversation.
"""

tools = [
    {
        "name": "claims_by_status",
        "description": "Get the list of IDs of insurance claims by its Status.",
        "input_schema": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "description": "Status of the claim, e.g. open",
                    "enum": ["open", "closed"],
                }
            },
            "required": ["status"],
        },
    },
    {
        "name": "claim_status",
        "description": "Get the status of an insurance claim by its ID.",
        "input_schema": {
            "type": "object",
            "properties": {
                "claim_id": {"type": "string", "description": "Claim ID, e.g. C101"}
            },
            "required": ["claim_id"],
        },
    },
    {
        "name": "claim_details",
        "description": "Get a claim's type, amount (in Australian dollars, AUD) and status by its ID.",
        "input_schema": {
            "type": "object",
            "properties": {
                "claim_id": {"type": "string", "description": "Claim ID, e.g. C101"}
            },
            "required": ["claim_id"],
        },
    },
    {
        "name": "total_amount",
        "description": "Calculate the total amount in Australian dollars (AUD) for a list of claim IDs.",
        "input_schema": {
            "type": "object",
            "properties": {
                "ids": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Claim IDs, e.g. ['C101', 'C102']",
                }
            },
            "required": ["ids"],
        },
    },
]


def run_agent(question, messages, max_steps=5):
    messages.append({"role": "user", "content": question})
    for step in range(max_steps):
        response = client.messages.create(
            model=MODEL,
            max_tokens=2000,
            tools=tools,
            messages=messages,
            system=SYSTEM,
        )

        # no tool needed: save and return the answer
        if response.stop_reason != "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            return "".join(b.text for b in response.content if b.type == "text")

        # save the model's request
        messages.append({"role": "assistant", "content": response.content})

        # run every tool it asked for
        results = []
        for block in response.content:
            if block.type == "tool_use":
                result = run_tool(block.name, block.input)
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(result),
                    }
                )
        messages.append({"role": "user", "content": results})

    return f"Stopped: no answer after {max_steps} step(s)."
