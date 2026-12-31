from src.agent import run_agent
from src.history import load_chat, save_chat


class ClaimsAgent:
    def __init__(self, chat_file):
        self.chat_file = chat_file
        self.chat = load_chat(chat_file)

    def ask(self, question: str) -> str:
        """Answer a question and save the conversation."""
        answer = run_agent(question, self.chat)
        save_chat(self.chat, self.chat_file)
        return answer

    def reset(self):
        """Start a new conversation."""
        self.chat = []
        save_chat(self.chat, self.chat_file)
