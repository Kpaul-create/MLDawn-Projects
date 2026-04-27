import os
import json
import httpx
from fastapi import HTTPException
from models import AnalysisResult, Bottleneck, RefactoringStep

STITCH_API_URL = "https://api.stitch.ai/v1/chat/completions" # Hypothetical Stitch API
STITCH_API_KEY = os.getenv("STITCH_API_KEY")

async def call_stitch_ai(prompt: str, system_message: str) -> str:
    if not STITCH_API_KEY:
        # Fallback for local testing if API key is not set
        raise HTTPException(status_code=500, detail="STITCH_API_KEY environment variable not set")

    headers = {
        "Authorization": f"Bearer {STITCH_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "stitch-code-v1",
        "messages": [
            {"role": "system", "content": system_message},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(STITCH_API_URL, headers=headers, json=payload, timeout=30.0)
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error communicating with Stitch AI: {str(e)}")

async def analyze_code(code: str, language: str) -> AnalysisResult:
    """
    Orchestrates the 3-step AI pipeline via Stitch AI API.
    Since we want to ensure the response is structured, we will ask the AI to return JSON.
    """
    system_prompt = f"""
    You are an expert software engineer and AI architect. Your task is to analyze the following {language} code.
    If the provided code is not a recognizable algorithmic solution, or contains severe syntax errors that prevent analysis,
    you MUST return a JSON object with this exact structure indicating the error:
    {{
        "error": "true",
        "message": "Description of why the code could not be analyzed."
    }}

    Otherwise, you must output a JSON object with EXACTLY this structure, nothing else:
    {{
        "time_complexity": "O(...)",
        "space_complexity": "O(...)",
        "bottlenecks": [
            {{"line_number": int, "description": "str"}}
        ],
        "refactoring_roadmap": [
            {{"step_number": int, "title": "str", "explanation": "str", "code_snippet": "str"}}
        ],
        "optimized_code": "str"
    }}

    Step 1 (Complexity Analysis): Identify current Big O time and space complexity.
    Step 2 (Bottleneck Identification): Pinpoint the exact lines of code causing performance lag.
    Step 3 (Refactoring Roadmap): Generate a step-by-step educational guide on how to optimize it using a better data structure. Do not just output the final code; teach the conceptual optimization.
    """

    user_prompt = f"Analyze the following {language} code:\n\n```{language}\n{code}\n```"

    try:
        result_text = await call_stitch_ai(user_prompt, system_prompt)

        # Strip potential markdown json formatting
        if result_text.startswith("```json"):
            result_text = result_text.replace("```json", "").replace("```", "").strip()
        elif result_text.startswith("```"):
            result_text = result_text.replace("```", "").strip()

        parsed_result = json.loads(result_text)

        # Handle the case where AI indicates code is invalid
        if parsed_result.get("error") == "true" or parsed_result.get("error") is True:
            raise HTTPException(status_code=400, detail=parsed_result.get("message", "Invalid code submission."))

        bottlenecks = [Bottleneck(**b) for b in parsed_result.get("bottlenecks", [])]
        roadmap = [RefactoringStep(**r) for r in parsed_result.get("refactoring_roadmap", [])]

        return AnalysisResult(
            time_complexity=parsed_result.get("time_complexity", "Unknown"),
            space_complexity=parsed_result.get("space_complexity", "Unknown"),
            bottlenecks=bottlenecks,
            refactoring_roadmap=roadmap,
            optimized_code=parsed_result.get("optimized_code", "")
        )
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Failed to parse AI response into valid JSON.")
