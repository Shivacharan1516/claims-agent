import logging

import anthropic

from src.agent import run_agent
from src.history import load_chat, save_chat
from src.timing import timed

logger = logging.getLogger(__name__)


class ClaimsAgent:
    def __init__(self, chat_file):
        self.chat_file = chat_file
        self.chat = load_chat(chat_file)

    @timed
    def ask(self, question: str) -> str:
        """Answer a question and save the conversation."""
        length_before = len(self.chat)
        try:
            answer = run_agent(question, self.chat)
        except anthropic.APIError as e:
            logger.error("API call failed: %s", e)
            del self.chat[length_before:]
            return "Sorry, I can't look up your claim right now. Please try again in a few minutes."
        save_chat(self.chat, self.chat_file)
        return answer

    def reset(self):
        """Start a new conversation."""
        self.chat = []
        save_chat(self.chat, self.chat_file)
