# Project settings

MODEL_NAME = "gemini-3.5-flash"   # Gemini model name
TEMPERATURE = 0                        # 0 = same answer every time
THINKING_LEVEL = "low"                 # model's internal thinking: "low" avoids malformed responses

# ReAct agent settings
MAX_STEPS = 6                          # maximum loop iterations
MAX_RETRIES = 2                        # maximum reflection retries on error

# Gemini API settings (for temporary errors like rate limits)
API_MAX_RETRIES = 3                    # how many times to call the API before giving up
API_RETRY_DELAY_SECONDS = 5            # base wait time between API retries
RETRY_TEMPERATURE = 0.4                # temperature used when retrying an empty response