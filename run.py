from pathlib import Path
import asyncio
import logging

# must run before the import below, because the claims load during it
logging.basicConfig(
    filename="agent.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
from src.claims_agent import ClaimsAgent, AgentUnavailable

CHAT_FILE = Path(__file__).parent / "chat_history.json"


async def main():
    agent = ClaimsAgent(CHAT_FILE)
    while True:
        question = input("You: ")
        if question.lower() == "quit":
            break
        if question.lower() == "new":
            agent.reset()  # clear the memory and file
            print("Started a new conversation.")
            continue  # go to the next question
        print("Agent: ", end="")
        try:
            async for text in agent.stream(question):
                print(text, end="", flush=True)
        except AgentUnavailable as e:
            print(e, end="")
        print()


if __name__ == "__main__":
    asyncio.run(main())
