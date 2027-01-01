import anthropic
import asyncio
from config import ANTHROPIC_API_KEY, MODEL
from src.tools import run_tool

client = anthropic.AsyncAnthropic(api_key=ANTHROPIC_API_KEY, max_retries=4)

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


async def stream_agent(question, messages, max_steps=5):
    """Answer a question, yielding the text as the model writes it."""
    messages.append({"role": "user", "content": question})
    for step in range(max_steps):
        async with client.messages.stream(
            model=MODEL,
            max_tokens=2000,
            tools=tools,
            messages=messages,
            system=SYSTEM,
        ) as stream:
            async for text in stream.text_stream:
                yield text
            response = await stream.get_final_message()

        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason != "tool_use":
            return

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
        if any(block.type == "text" for block in response.content):
            yield "\n"

    yield f"Stopped: no answer after {max_steps} step(s)."


async def run_agent(question, messages, max_steps=5):
    """Answer a question and return the full text at once."""
    pieces = [text async for text in stream_agent(question, messages, max_steps)]
    return "".join(pieces)
