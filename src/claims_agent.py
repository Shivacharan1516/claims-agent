import logging

import anthropic
import time

from src.agent import stream_agent
from src.history import load_chat, save_chat

logger = logging.getLogger(__name__)


class AgentUnavailable(Exception):
    """The model could not be reached."""


class ClaimsAgent:
    def __init__(self, chat_file):
        self.chat_file = chat_file
        self.chat = load_chat(chat_file)

    def reset(self):
        """Start a new conversation."""
        self.chat = []
        save_chat(self.chat, self.chat_file)

    async def stream(self, question: str):
        """Yield the answer piece by piece, then save the conversation."""
        length_before = len(self.chat)
        start = time.perf_counter()
        try:
            async for text in stream_agent(question, self.chat):
                yield text
        except anthropic.APIError as e:
            logger.error("API call failed: %s", e)
            del self.chat[length_before:]
            raise AgentUnavailable(
                "Sorry, I can't look up your claim right now. Please try again in a few minutes."
            ) from e
        save_chat(self.chat, self.chat_file)
        logger.info("Answered in %.0f ms", (time.perf_counter() - start) * 1000)

    async def ask(self, question: str) -> str:
        """Return the full answer at once."""
        return "".join([text async for text in self.stream(question)])
