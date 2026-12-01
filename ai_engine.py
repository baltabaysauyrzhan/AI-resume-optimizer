"""Analyze resume alignment with a job description using Gemini."""

import json
import os
from pathlib import Path
from typing import Any


_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "match_score": {
            "type": "INTEGER",
            "minimum": 0,
            "maximum": 100,
            "description": "Estimated resume fit, as an integer from 0 to 100.",
        },
        "summary": {
            "type": "STRING",
            "description": "A concise assessment of overall alignment in 2-3 sentences.",
        },
        "missing_skills": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": "Key job requirements missing or weak in the resume.",
        },
        "strengths": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": "Strong resume points that match the job description.",
        },
        "resume_improvements": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": "Concrete, tailored suggestions or rewritten bullet ideas.",
        },
    },
    "required": [
        "match_score",
        "summary",
        "missing_skills",
        "strengths",
        "resume_improvements",
    ],
    "additionalProperties": False,
}


def analyze_resume_match(
    resume_text: str,
    job_description: str,
    model_name: str = "gemini-2.5-flash",
) -> dict:
    """Return a structured Gemini assessment of resume-job fit.

    The API key is read from GEMINI_API_KEY. If a local .env file exists,
    python-dotenv loads it without replacing already-set environment values.
    """
    if not isinstance(resume_text, str) or not resume_text.strip():
        raise ValueError("resume_text must be a non-empty string.")
    if not isinstance(job_description, str) or not job_description.strip():
        raise ValueError("job_description must be a non-empty string.")
    if not isinstance(model_name, str) or not model_name.strip():
        raise ValueError("model_name must be a non-empty string.")

    # Load local development configuration only when a .env file is present.
    env_file = Path(".env")
    if env_file.is_file():
        try:
            from dotenv import load_dotenv
        except ImportError as exc:
            raise RuntimeError(
                "Loading .env files requires python-dotenv; install project requirements."
            ) from exc
        load_dotenv(dotenv_path=env_file, override=False)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to the environment or a local .env file."
        )

    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise RuntimeError(
            "Gemini support requires google-genai; install project requirements."
        ) from exc

    prompt = (
        "Compare the resume with the job description. Assess demonstrated fit "
        "rather than making assumptions. Return a match_score from 0 to 100, "
        "a concise 2-3 sentence summary, key missing or weak skills, existing "
        "matching strengths, and concrete job-specific improvement suggestions "
        "or rewritten bullet ideas. Be accurate and do not invent experience.\n\n"
        f"RESUME:\n{resume_text.strip()}\n\n"
        f"JOB DESCRIPTION:\n{job_description.strip()}"
    )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=_RESPONSE_SCHEMA,
            ),
        )
    except Exception as exc:
        raise RuntimeError("Gemini API request failed.") from exc

    try:
        result: Any = json.loads(response.text)
    except (AttributeError, TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError("Gemini returned an empty or invalid JSON response.") from exc

    expected_keys = set(_RESPONSE_SCHEMA["required"])
    if not isinstance(result, dict) or set(result) != expected_keys:
        raise RuntimeError("Gemini response is missing required analysis fields.")

    score = result["match_score"]
    if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 100:
        raise RuntimeError("Gemini response match_score must be an integer from 0 to 100.")
    if not isinstance(result["summary"], str) or not result["summary"].strip():
        raise RuntimeError("Gemini response summary must be a non-empty string.")
    for field in ("missing_skills", "strengths", "resume_improvements"):
        values = result[field]
        if not isinstance(values, list) or not all(
            isinstance(value, str) for value in values
        ):
            raise RuntimeError(f"Gemini response {field} must be a list of strings.")

    return result
