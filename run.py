from src.agent import run_agent

if __name__ == "__main__":
    chat = []
    while True:
        question = input("You: ")
        if question.lower() == "quit":
            break
        print("Agent:", run_agent(question, chat))
