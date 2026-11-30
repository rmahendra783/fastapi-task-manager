import os
from openai import OpenAI
from app.schemas.task import AITaskAnalyzeResponse


def analyze_task_with_ai(goal: str) -> AITaskAnalyzeResponse:
    client = OpenAI(
        base_url=os.getenv("LLM_BASE_URL", "http://localhost:11434/v1"),
        api_key=os.getenv("LLM_API_KEY", "ollama"),
    )
    model_name = os.getenv("LLM_MODEL", "llama3.2:1b")

    completion = client.beta.chat.completions.parse(
        model=model_name,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a senior engineering lead. Analyze the user's task goal and return: "
                    "goal (exact input), suggested_priority ('low', 'medium', or 'high'), "
                    "estimated_minutes (integer), and subtasks (list of 3 to 5 short actionable steps)."
                ),
            },
            {"role": "user", "content": goal},
        ],
        response_format=AITaskAnalyzeResponse,
    )

    return completion.choices[0].message.parsed
