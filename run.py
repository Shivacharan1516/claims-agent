from pathlib import Path

from src.agent import run_agent
from src.history import load_chat, save_chat

CHAT_FILE = Path(__file__).parent / "chat_history.json"

if __name__ == "__main__":
    chat = load_chat(CHAT_FILE)
    while True:
        question = input("You: ")
        if question.lower() == "quit":
            break
        if question.lower() == "new":
            chat.clear()  # clear the memory
            save_chat([], CHAT_FILE)  # clear the file
            print("Started a new conversation.")
            continue  # go to the next question
        print("Agent:", run_agent(question, chat))
        save_chat(chat, CHAT_FILE)
