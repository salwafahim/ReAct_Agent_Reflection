import re


def _clean(value):
    """Remove spaces, quotes and backticks around a value."""
    return value.strip().strip("`'\"").strip()


def parse_llm_output(text):
    """
    Parse the LLM response.

    Returns a dictionary with:
      type:          "action", "final" or "error"
      thought:       the Thought text (or "")
      action:        tool name (for type "action")
      action_input:  tool input (for type "action")
      final_answer:  answer text (for type "final")
      error:         error message (for type "error")

    Small formatting differences are accepted, for example
    "FinalAnswer:" / "final answer:" / "Action  Input:".
    """
    result = {
        "type": "error",
        "thought": "",
        "action": None,
        "action_input": None,
        "final_answer": None,
        "error": None,
    }

    if not text or not text.strip():
        result["error"] = "Empty response from LLM"
        return result

    if text.startswith("ERROR:"):
        result["error"] = text
        return result

    # If the LLM invented its own Observation, ignore everything after it
    text = re.split(r"Observation\s*:", text, flags=re.IGNORECASE)[0].strip()

    flags = re.IGNORECASE | re.DOTALL

    thought_match = re.search(
        r"Thought\s*:\s*(.*?)\s*(?=Action\s*:|Final\s*Answer\s*:|$)", text, flags
    )
    action_match = re.search(r"Action\s*:\s*(.+)", text, re.IGNORECASE)
    input_match = re.search(r"Action\s*Input\s*:\s*(.+)", text, re.IGNORECASE)
    final_match = re.search(r"Final\s*Answer\s*:\s*(.*)", text, flags)

    if thought_match:
        result["thought"] = thought_match.group(1).strip()

    # Case 1: the LLM wants to use a tool
    if action_match:
        if not input_match:
            result["error"] = "Action found but 'Action Input' is missing"
            return result
        result["type"] = "action"
        result["action"] = _clean(action_match.group(1)).lower()
        result["action_input"] = _clean(input_match.group(1))
        return result

    # Case 2: the LLM gave the final answer
    if final_match:
        result["type"] = "final"
        result["final_answer"] = final_match.group(1).strip()
        return result

    # Case 3: wrong format
    result["error"] = "Could not find 'Action' or 'Final Answer' in the response"
    return result


# For testing only
if __name__ == "__main__":
    samples = [
        "Thought: I need to multiply.\nAction: calculator\nAction Input: 25*4",
        "Thought: I know the answer.\nFinal Answer: The result is 100.",
        "Thought: I know the answer.\nFinalAnswer: The result is 100.",
        "Thought: Need weather.\nAction: Weather\nAction Input: 'Lahore'",
        "Thought: Need weather.\nAction: weather",
        "The answer is probably 100.",
        "Thought: Multiply.\nAction: calculator\nAction Input: 5*5\nObservation: 25\nFinal Answer: 25",
        "",
    ]
    for sample in samples:
        print(repr(sample))
        print("  ->", parse_llm_output(sample))
        print()