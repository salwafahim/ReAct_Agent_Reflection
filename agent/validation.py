import re
from tools import TOOLS

MAX_INPUT_LENGTH = 200

# Calculator input may only contain these characters
CALCULATOR_PATTERN = re.compile(r"^[0-9A-Za-z_+\-*/%^().,\s]+$")

# A city name must not contain digits or these symbols
CITY_FORBIDDEN_PATTERN = re.compile(r"[\d=+*/<>{}\[\]()\\|;:@#$%^&!?]")


def validate_action(action, action_input):
    """
    Check a tool request before running it.

    Returns a tuple: (is_valid, error_message)
    If is_valid is True, error_message is an empty string.
    """
    # 1. The tool must exist
    if action not in TOOLS:
        available = ", ".join(TOOLS.keys())
        return False, f"Unknown tool '{action}'. Available tools: {available}"

    # 2. The input must not be empty
    if not action_input or not action_input.strip():
        return False, "Action Input is empty"

    # 3. The input must not be too long
    if len(action_input) > MAX_INPUT_LENGTH:
        return False, f"Action Input is too long (max {MAX_INPUT_LENGTH} characters)"

    # 4. Tool-specific checks
    if action == "calculator":
        return _validate_calculator_input(action_input)

    if action == "weather":
        return _validate_weather_input(action_input)

    return True, ""


def _validate_calculator_input(expression):
    """Check that the calculator input looks like a math expression."""
    if not CALCULATOR_PATTERN.match(expression):
        return False, "Calculator input contains invalid characters"

    if not re.search(r"\d|pi", expression):
        return False, "Calculator input must contain at least one number"

    if expression.count("(") != expression.count(")"):
        return False, "Calculator input has unbalanced parentheses"

    return True, ""


def _validate_weather_input(city):
    """Check that the weather input looks like a city name."""
    if CITY_FORBIDDEN_PATTERN.search(city):
        return False, "City name must not contain numbers or special symbols"

    return True, ""


# For testing only
if __name__ == "__main__":
    tests = [
        ("calculator", "25*4"),
        ("calculator", "sqrt(16) + 2"),
        ("calculator", "2 +"),
        ("calculator", "hello world"),
        ("calculator", "(2+3"),
        ("calculator", "__import__('os')"),
        ("weather", "Lahore"),
        ("weather", "New York"),
        ("weather", "Lahore123"),
        ("weather", ""),
        ("google_search", "Lahore"),
    ]
    for action, action_input in tests:
        valid, message = validate_action(action, action_input)
        status = "VALID  " if valid else "INVALID"
        print(f"{status} {action!r:16} {action_input!r:22} {message}")