from .agent import GeminiAgent


def main() -> None:
    try:
        agent = GeminiAgent()
    except RuntimeError as error:
        print(error)
        return

    print("Demo AI Agent (type 'exit' to quit)")
    while True:
        try:
            prompt = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if prompt.lower() in {"exit", "quit"}:
            print("Goodbye!")
            break
        if not prompt:
            continue

        try:
            print(f"Agent: {agent.generate(prompt)}")
        except Exception as error:
            print(f"Error: {error}")
