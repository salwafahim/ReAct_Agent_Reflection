from agent.react_agent import run_agent


def ask_reflection_mode():
    """Ask the user whether reflection should be used."""
    while True:
        answer = input("Use reflection? (y/n): ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no"):
            return False
        print("Please type y or n.")


def main():
    print("=" * 50)
    print("ReAct Agent (type 'exit' to quit)")
    print("=" * 50)

    use_reflection = ask_reflection_mode()
    print(f"Reflection is {'ON' if use_reflection else 'OFF'}")

    while True:
        question = input("\nYour question: ").strip()

        if question.lower() in ("exit", "quit"):
            print("Goodbye!")
            break

        if not question:
            print("Please type a question.")
            continue

        result = run_agent(question, use_reflection=use_reflection)

        print("\n" + "=" * 50)
        if result["status"] == "success":
            print(f"FINAL ANSWER: {result['final_answer']}")
        else:
            print(f"AGENT STOPPED ({result['status']}): {result['error']}")
        print(f"Steps used: {result['steps_used']}")
        print(f"Errors: {result['errors_count']} | Reflection retries: {result['retries_used']}")
        if result["recovered"]:
            print("The agent recovered from an error using reflection.")
        print(f"Log saved: {result.get('log_file')}")
        print("=" * 50)


if __name__ == "__main__":
    main()