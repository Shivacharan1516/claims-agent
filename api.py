from pathlib import Path
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

from src.claims_agent import ClaimsAgent, AgentUnavailable
from fastapi import FastAPI, HTTPException

from src.tools import CLAIM_DETAILS, claim_details

app = FastAPI(title="Claims API")
CHATS = Path(__file__).parent / "chats"
CHATS.mkdir(exist_ok=True)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)
    chat_id: UUID | None = None


class AskResponse(BaseModel):
    answer: str
    chat_id: UUID


@app.post("/ask")
async def ask(request: AskRequest) -> AskResponse:
    """Ask the claims agent a question."""
    chat_id = request.chat_id or uuid4()
    agent = ClaimsAgent(CHATS / f"chat_{chat_id}.json")
    try:
        answer = await agent.ask(request.question)
    except AgentUnavailable as e:
        raise HTTPException(status_code=503, detail=str(e))
    return AskResponse(answer=answer, chat_id=chat_id)


@app.get("/claims/{claim_id}")
def get_claim(claim_id: str):
    """Return one claim by its ID."""
    claim_id = claim_id.upper()
    if claim_id not in CLAIM_DETAILS:
        raise HTTPException(status_code=404, detail=f"Claim {claim_id} not found")
    return claim_details(claim_id)
