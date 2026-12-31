from typing import Literal

from pydantic import BaseModel


class Claim(BaseModel):
    claim_id: str
    amount: int
    status: Literal["open", "closed"]
    type: str
