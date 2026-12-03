from .agent import GeminiAgent


def main() -> None:
    try:
        agent = GeminiAgent()
    except RuntimeError as error:
        print(error)
        return

    print("Travel Concierge (type 'exit' to quit)")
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
            print("Researching and refining your itinerary (up to 5 rounds)...")
            print(f"Concierge: {agent.plan_travel(prompt)}")
        except Exception as error:
            print(f"Error: {error}")
