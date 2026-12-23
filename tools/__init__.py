from tools.calculator import calculator
from tools.weather import get_weather

# Tool registry: tool name -> function
TOOLS = {
    "calculator": calculator,
    "weather": get_weather,
}

# Short descriptions that will be shown to the LLM in the prompt
TOOL_DESCRIPTIONS = {
    "calculator": "Evaluates a math expression. Input: a math expression like 25*4 or sqrt(16).",
    "weather": "Gets current weather for a city. Input: a city name like Lahore.",
}