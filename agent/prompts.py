from tools import TOOL_DESCRIPTIONS

# System prompt: the role, tools, rules and format (same at every step)
SYSTEM_PROMPT_TEMPLATE = """You are a ReAct agent. Solve the question step by step using tools.

Tools:
{tool_descriptions}

Rules:
- Use the calculator for all math. Use the weather tool for all weather questions (one call per city).
- Never guess any number. Use only values from the question or from an Observation.
- One action per response. Action must be one of: {tool_names}
- Never write the Observation yourself.
- If an Observation shows an ERROR, read the Reflection note after it and fix the problem in your next step.

Format for a tool step:
Thought: your reasoning
Action: tool name
Action Input: tool input

Format when you are done:
Thought: your reasoning
Final Answer: your answer

Example:
Question: What is the temperature in Paris in Fahrenheit?
Thought: I need the temperature in Paris first.
Action: weather
Action Input: Paris
Observation: Paris, France: 10.0 C, Overcast.
Thought: Now I convert 10 C to Fahrenheit.
Action: calculator
Action Input: 10*9/5+32
Observation: 50
Thought: I have the answer.
Final Answer: It is 50 F in Paris."""

# User prompt: changes at every step (question + everything that happened so far)
USER_PROMPT_TEMPLATE = """Question: {question}
{history}"""

# Reflection prompt: used only when a step fails
REFLECTION_SYSTEM_PROMPT = """You are the reflection module of a ReAct agent. A step of the agent failed.
Write a short reflection note (2 to 3 sentences) that says:
1. What went wrong.
2. What the agent should do differently in the next step.
Do not call tools. Do not answer the question. Write plain text only."""

REFLECTION_USER_TEMPLATE = """Available tools: {tool_names}

Question: {question}

Steps so far:
{history}
Failed step:
{failed_response}

Error type: {error_type}
Error message: {error_message}

Write the reflection note."""


def _format_tool_descriptions():
    """Turn the tool dictionary into lines like '- calculator: ...'."""
    return "\n".join(f"- {name}: {desc}" for name, desc in TOOL_DESCRIPTIONS.items())


def build_system_prompt():
    """Build the system instruction (the same for every step)."""
    return SYSTEM_PROMPT_TEMPLATE.format(
        tool_descriptions=_format_tool_descriptions(),
        tool_names=", ".join(TOOL_DESCRIPTIONS.keys()),
    )


def build_user_prompt(question, history=""):
    """Build the user message (question + history so far)."""
    return USER_PROMPT_TEMPLATE.format(question=question, history=history)


def build_reflection_prompt(question, history, failed_response, error_type, error_message):
    """Build the message that asks the LLM to reflect on a failed step."""
    return REFLECTION_USER_TEMPLATE.format(
        tool_names=", ".join(TOOL_DESCRIPTIONS.keys()),
        question=question,
        history=history if history else "(none)\n",
        failed_response=failed_response,
        error_type=error_type,
        error_message=error_message,
    )


# For testing only
if __name__ == "__main__":
    from gemini_client import call_llm

    system_prompt = build_system_prompt()
    user_prompt = build_user_prompt("What is the temperature in Lahore?")

    print("=== SYSTEM PROMPT ===")
    print(system_prompt)
    print("\n=== USER PROMPT ===")
    print(user_prompt)

    print("\n=== GEMINI RESPONSE ===")
    print(call_llm(user_prompt, system_instruction=system_prompt, stop_sequences=["Observation:"]))