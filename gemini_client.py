import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from config import (
    MODEL_NAME,
    TEMPERATURE,
    THINKING_LEVEL,
    RETRY_TEMPERATURE,
    API_MAX_RETRIES,
    API_RETRY_DELAY_SECONDS,
)

# Load the API key from the .env file
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

# Create the Gemini client
client = genai.Client(api_key=api_key)

# Error messages that usually mean "try again in a few seconds"
TEMPORARY_ERROR_MARKERS = ("429", "503", "RESOURCE_EXHAUSTED", "UNAVAILABLE")


def _is_temporary_error(message):
    """Return True if the error is probably temporary (rate limit, busy server)."""
    return any(marker in message for marker in TEMPORARY_ERROR_MARKERS)


def _describe_empty_response(response):
    """Explain why a response has no text (for debugging)."""
    try:
        if response.candidates:
            reason = response.candidates[0].finish_reason
        else:
            reason = "no candidates"
    except Exception:
        reason = "unknown"
    feedback = getattr(response, "prompt_feedback", None)
    return f"finish_reason={reason}, prompt_feedback={feedback}"


def call_llm(prompt, system_instruction=None, stop_sequences=None):
    """
    Send a prompt to Gemini and return the response text.

    prompt:             the user message (question + history so far)
    system_instruction: the role and rules for the model (sent separately)
    stop_sequences:     list of strings; the model stops generating when it
                        is about to write one of them (e.g. ["Observation:"])

    Returns the response text, or a string starting with "ERROR:" on failure.
    Temporary errors and empty responses are retried automatically.
    """
    last_error = ""

    # A lower thinking level avoids MALFORMED_RESPONSE errors on this model
    thinking_config = (
        types.ThinkingConfig(thinking_level=THINKING_LEVEL) if THINKING_LEVEL else None
    )

    for attempt in range(1, API_MAX_RETRIES + 1):
        # First attempt uses the normal temperature. Retries use a slightly
        # higher one, because the same input at temperature 0 gives the same
        # (empty) output again.
        temperature = TEMPERATURE if attempt == 1 else RETRY_TEMPERATURE

        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=temperature,
            stop_sequences=stop_sequences,
            thinking_config=thinking_config,
        )

        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt,
                config=config,
            )
            text = response.text
            if text and text.strip():
                return text

            # The call worked but there is no text: retry
            last_error = (
                "LLM returned an empty response "
                f"({_describe_empty_response(response)})"
            )
            can_retry = True

        except Exception as e:
            last_error = f"LLM call failed - {e}"
            can_retry = _is_temporary_error(str(e))

        if can_retry and attempt < API_MAX_RETRIES:
            time.sleep(API_RETRY_DELAY_SECONDS * attempt)
            continue
        break

    return f"ERROR: {last_error}"


# For testing only
if __name__ == "__main__":
    print("Test 1: system instruction")
    print(call_llm(
        "Say hello.",
        system_instruction="You are a pirate. Reply in one short line.",
    ))

    print("\nTest 2: stop sequence")
    print(call_llm(
        "Count from 1 to 10, separated by commas.",
        stop_sequences=["5"],
    ))