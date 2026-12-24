import json
import logging
import os
from datetime import datetime

# The logs folder is in the project's main folder (one level above "agent")
LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")

_text_logger = logging.getLogger("react_agent")
_text_logger.setLevel(logging.INFO)
_text_logger.propagate = False


def _get_text_logger():
    """Create the text logger (logs/agent.log) the first time it is needed."""
    if not _text_logger.handlers:
        os.makedirs(LOG_DIR, exist_ok=True)
        handler = logging.FileHandler(os.path.join(LOG_DIR, "agent.log"), encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s | %(message)s"))
        _text_logger.addHandler(handler)
    return _text_logger


def save_run_log(result):
    """
    Save one agent run to disk.

    1. A JSON file with every detail of the run (one file per run).
    2. A one-line summary appended to logs/agent.log.

    Returns the path of the JSON file.
    """
    os.makedirs(LOG_DIR, exist_ok=True)

    now = datetime.now()
    mode = "reflection_on" if result.get("use_reflection") else "reflection_off"
    filename = f"run_{now.strftime('%Y%m%d_%H%M%S_%f')}_{mode}.json"
    path = os.path.join(LOG_DIR, filename)

    record = {"timestamp": now.isoformat(timespec="seconds"), **result}
    with open(path, "w", encoding="utf-8") as file:
        json.dump(record, file, indent=2, ensure_ascii=False)

    _get_text_logger().info(
        "mode=%s status=%s steps=%s errors=%s retries=%s recovered=%s question=%r",
        mode,
        result.get("status"),
        result.get("steps_used"),
        result.get("errors_count"),
        result.get("retries_used"),
        result.get("recovered"),
        result.get("question"),
    )

    return path


# For testing only
if __name__ == "__main__":
    fake_result = {
        "question": "Test question",
        "use_reflection": True,
        "status": "success",
        "final_answer": "Test answer",
        "error": None,
        "steps_used": 1,
        "errors_count": 0,
        "retries_used": 0,
        "recovered": False,
        "tools_used": [],
        "trace": [],
    }
    print("Saved:", save_run_log(fake_result))