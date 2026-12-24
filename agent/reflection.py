from gemini_client import call_llm
from agent.prompts import REFLECTION_SYSTEM_PROMPT, build_reflection_prompt

MAX_NOTE_LENGTH = 500


def generate_reflection(question, history, failed_response, error_type, error_message):
    """
    Ask the LLM to reflect on a failed step.

    Returns a short note that says what went wrong and what to do next.
    If the LLM call itself fails, a simple fallback note is returned,
    so the agent can still retry.
    """
    prompt = build_reflection_prompt(
        question, history, failed_response, error_type, error_message
    )
    note = call_llm(prompt, system_instruction=REFLECTION_SYSTEM_PROMPT)

    if note.startswith("ERROR:"):
        note = (
            f"The last step failed ({error_message}). "
            "Check the tool name and input, then try a corrected step."
        )

    # Keep the note short and on a single line so the history stays clean
    note = " ".join(note.split())
    return note[:MAX_NOTE_LENGTH]


# For testing only
if __name__ == "__main__":
    note = generate_reflection(
        question="What is 10 divided by 0?",
        history="",
        failed_response="Thought: I need to divide.\nAction: calculator\nAction Input: 10/0",
        error_type="tool_error",
        error_message="ERROR: Division by zero",
    )
    print("Reflection note:")
    print(note)