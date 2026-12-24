import time

from config import MAX_STEPS, MAX_RETRIES
from gemini_client import call_llm
from agent.prompts import build_system_prompt, build_user_prompt
from agent.parser import parse_llm_output
from agent.validation import validate_action
from agent.reflection import generate_reflection
from agent.logger import save_run_log
from tools import TOOLS

MAX_FAILED_TEXT_LENGTH = 500


def _print_step(entry):
    """Print one step of the agent in a readable way."""
    print(f"\n--- Step {entry['step']} ---")
    if entry["thought"]:
        print(f"Thought: {entry['thought']}")
    if entry["action"]:
        print(f"Action: {entry['action']}")
        print(f"Action Input: {entry['action_input']}")
    if entry["observation"]:
        print(f"Observation: {entry['observation']}")
    if entry["error"]:
        message = entry["error"]
        print(message if message.startswith("ERROR:") else f"ERROR: {message}")
    if entry["reflection"]:
        print(f"Reflection: {entry['reflection']}")


def _as_error_message(message):
    """Make sure an error message starts with 'ERROR:'."""
    return message if message.startswith("ERROR:") else f"ERROR: {message}"


def _failed_text(raw_output):
    """The failed LLM response, without any invented Observation, kept short."""
    text = raw_output.split("Observation:")[0].strip()
    return text[:MAX_FAILED_TEXT_LENGTH]


def run_agent(question, use_reflection=True, verbose=True, save_log=True):
    """
    Run the ReAct loop for one question.

    use_reflection: if True, a failed step is followed by a reflection note
                    and the agent tries again (up to MAX_RETRIES times).
                    If False, the agent stops at the first error.
    verbose:        if True, print every step to the terminal.
    save_log:       if True, save the run to the logs folder.

    Returns a dictionary with:
      question, use_reflection, status, final_answer, error, steps_used,
      errors_count, retries_used, recovered, tools_used, trace,
      duration_seconds, log_file

    status is one of:
      "success"    -> the LLM gave a Final Answer
      "max_steps"  -> the step limit was reached without a Final Answer
      "failed"     -> an error stopped the agent
    """
    system_prompt = build_system_prompt()
    start_time = time.time()
    history = ""        # everything that happened so far
    trace = []          # one record per step (used for logging)
    errors_count = 0    # how many steps failed
    retries_used = 0    # how many times reflection was used
    tools_used = []     # tools the agent tried to run

    result = {
        "question": question,
        "use_reflection": use_reflection,
        "status": None,
        "final_answer": None,
        "error": None,
        "steps_used": 0,
    }

    for step in range(1, MAX_STEPS + 1):
        result["steps_used"] = step

        # 1. THOUGHT: ask the LLM what to do next
        user_prompt = build_user_prompt(question, history)
        raw_output = call_llm(
            user_prompt,
            system_instruction=system_prompt,
            stop_sequences=["Observation:"],
        )

        entry = {
            "step": step,
            "raw_output": raw_output,
            "thought": "",
            "action": None,
            "action_input": None,
            "observation": None,
            "error": None,
            "error_type": None,
            "reflection": None,
        }

        # An LLM/API failure is not a reasoning mistake, so reflection cannot help
        if raw_output.startswith("ERROR:"):
            entry["error"] = raw_output
            entry["error_type"] = "llm_error"
            trace.append(entry)
            errors_count += 1
            result["status"] = "failed"
            result["error"] = raw_output
            if verbose:
                _print_step(entry)
            break

        # 2. PARSE: split the LLM text into thought / action / input
        parsed = parse_llm_output(raw_output)
        entry["thought"] = parsed["thought"]
        entry["action"] = parsed["action"]
        entry["action_input"] = parsed["action_input"]

        error_type = None
        error_message = None

        # 3. The LLM gave the final answer -> stop
        if parsed["type"] == "final":
            trace.append(entry)
            result["status"] = "success"
            result["final_answer"] = parsed["final_answer"]
            if verbose:
                _print_step(entry)
            break

        if parsed["type"] == "error":
            # The response had the wrong format
            error_type = "format_error"
            error_message = _as_error_message(parsed["error"])
        else:
            # 4. VALIDATE: is the tool request safe to run?
            is_valid, message = validate_action(parsed["action"], parsed["action_input"])
            if not is_valid:
                error_type = "invalid_action"
                error_message = _as_error_message(message)
            else:
                # 5. ACTION: run the tool
                tools_used.append(parsed["action"])
                observation = TOOLS[parsed["action"]](parsed["action_input"])

                if observation.startswith("ERROR:"):
                    error_type = "tool_error"
                    error_message = observation
                else:
                    # 6. OBSERVATION: save the result for the next step
                    entry["observation"] = observation
                    trace.append(entry)
                    if verbose:
                        _print_step(entry)
                    history += (
                        f"Thought: {parsed['thought']}\n"
                        f"Action: {parsed['action']}\n"
                        f"Action Input: {parsed['action_input']}\n"
                        f"Observation: {observation}\n"
                    )
                    continue

        # ---- If we reach this point, the step failed ----
        errors_count += 1
        entry["error"] = error_message
        entry["error_type"] = error_type

        # 7. REFLECTION: think about the error and try again
        if use_reflection and retries_used < MAX_RETRIES:
            retries_used += 1
            failed_text = _failed_text(raw_output)
            note = generate_reflection(
                question, history, failed_text, error_type, error_message
            )
            entry["reflection"] = note
            trace.append(entry)
            if verbose:
                _print_step(entry)
            history += (
                f"{failed_text}\n"
                f"Observation: {error_message}\n"
                f"Reflection: {note}\n"
            )
            continue

        # No reflection (or no retries left) -> the agent stops
        trace.append(entry)
        result["status"] = "failed"
        result["error"] = error_message
        if verbose:
            _print_step(entry)
        break

    # The loop finished without a Final Answer and without a stop error
    if result["status"] is None:
        result["status"] = "max_steps"
        result["error"] = f"Stopped: max step limit ({MAX_STEPS}) reached"
        if verbose:
            print(f"\n{result['error']}")

    result["errors_count"] = errors_count
    result["retries_used"] = retries_used
    result["recovered"] = result["status"] == "success" and errors_count > 0
    result["tools_used"] = tools_used
    result["trace"] = trace
    result["duration_seconds"] = round(time.time() - start_time, 2)

    # 8. LOG: save the whole run to disk
    if save_log:
        result["log_file"] = save_run_log(result)

    return result