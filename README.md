# ReAct Agent with Reflection

## Project Description

This project implements a custom ReAct (Reasoning and Acting) Agent with a Reflection Mechanism using the Gemini Large Language Model (LLM).

The agent uses external tools to perform mathematical calculations and retrieve real-time weather information. It evaluates its results through reflection and attempts to correct errors before generating the final response.

## Objectives

- Implement the ReAct reasoning and acting mechanism.
- Integrate Gemini LLM with external tools.
- Perform mathematical calculations.
- Retrieve real-time weather information.
- Implement reflection and self-correction.
- Validate tool responses and handle errors.

## Technologies Used

- Python
- Gemini API
- Open-Meteo API
- VS Code
- Git and GitHub

## Project Structure

```text
ReAct_Agent_Reflection/
│
├── config.py
├── gemini_client.py
├── main.py
├── requirements.txt
├── README.md
├── .env
├── .gitignore
│
├── tools/
│   ├── __init__.py
│   ├── calculator.py
│   └── weather.py
│
└── agent/
    ├── __init__.py
    ├── prompts.py
    ├── parser.py
    ├── validation.py
    ├── reflection.py
    ├── logger.py
    └── react_agent.py
```

## Key Features

- Gemini LLM integration
- Automatic tool selection
- Mathematical calculation tool
- Real-time weather tool
- Response parsing and validation
- Reflection and self-correction
- Execution logging
- Iterative ReAct loop

## System Workflow

1. User enters a question.
2. The LLM analyzes the question.
3. The agent selects an appropriate tool.
4. The selected tool executes the action.
5. The agent receives the observation.
6. The reflection mechanism evaluates the result.
7. If the result is incorrect, the agent retries within the allowed loop limit.
8. The agent generates the final response.

## Installation

### 1. Clone the Repository

Clone the repository and open the project folder in VS Code.

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Key

Create a `.env` file in the root directory and add your Gemini API key according to the project configuration.

Do not upload the `.env` file to GitHub.

### 6. Run the Project

```bash
python main.py
```

## Team Contributions

### Member 1
- Project configuration
- Gemini API integration
- Calculator tool
- Weather tool
- Project documentation

### Member 2
- Tool registry
- Agent prompts
- Response parser
- Response validation

### Member 3
- Reflection mechanism
- Logging system
- ReAct agent loop
- Main execution pipeline

## Future Improvements

- Integration of additional tools
- Advanced reflection mechanisms
- Improved error handling
- Long-term memory integration