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
            "description": (
                "A clear 4-5 sentence assessment of seniority fit, core stack "
                "alignment, biggest gaps, and whether to apply now or improve first."
            ),
        },
        "missing_skills": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": (
                "Key requirements missing or weak in the resume, with one concise "
                "sentence explaining why each gap matters for this job."
            ),
        },
        "strengths": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": (
                "Strong matches, each described in one concise sentence with "
                "concrete evidence from the resume rather than a bare keyword."
            ),
        },
        "resume_improvements": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "description": (
                "Four to six detailed, actionable recommendations, such as specific "
                "bullets to rewrite, metrics to add, and projects or skills to highlight."
            ),
        },
        "rewritten_summary": {
            "type": "STRING",
            "description": (
                "A tailored 3-4 sentence Professional Summary based only on truthful "
                "facts from the resume and aligned with the job description."
            ),
        },
        "rewritten_bullets": {
            "type": "ARRAY",
            "items": {"type": "STRING"},
            "minItems": 2,
            "maxItems": 3,
            "description": (
                "Two or three improved, impact-oriented experience bullets tailored "
                "to the job keywords without inventing facts."
            ),
        },
    },
    "required": [
        "match_score",
        "summary",
        "missing_skills",
        "strengths",
        "resume_improvements",
    ],
}


def analyze_resume_match(
    resume_text: str,
    job_description: str,
    model_name: str = "gemini-3.5-flash-lite",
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
        "Compare the resume with the job description and assess demonstrated fit, "
        "not assumptions. Return the same structured JSON fields requested in the "
        "response schema. Make every recommendation specific to this vacancy and "
        "ground every claim in the resume; never invent skills, responsibilities, "
        "seniority, achievements, or metrics.\n\n"
        "For summary, write 4-5 clear sentences covering seniority fit, core stack "
        "alignment, the biggest gaps, and a practical takeaway on whether to apply "
        "now or improve the resume first. For strengths, write one concise sentence "
        "per item and cite concrete evidence from the resume instead of listing a "
        "bare keyword. For missing_skills, write one concise sentence per item "
        "explaining why that requirement matters for this specific job description. "
        "For resume_improvements, provide 4-6 detailed, actionable recommendations: "
        "name specific bullets to rewrite, relevant metrics to add only when "
        "supported by the resume, and projects or skills to highlight.\n\n"
        "Also provide rewritten_summary as a tailored 3-4 sentence Professional "
        "Summary and rewritten_bullets as 2-3 improved, impact-oriented experience "
        "bullets. Use job keywords naturally and rely only on truthful resume facts.\n\n"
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

    required_keys = set(_RESPONSE_SCHEMA["required"])
    optional_keys = {"rewritten_summary", "rewritten_bullets"}
    if (
        not isinstance(result, dict)
        or not required_keys.issubset(result)
        or not set(result).issubset(required_keys | optional_keys)
    ):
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

    # Older model responses may omit rewrite fields; keep their results usable.
    result.setdefault(
        "rewritten_summary", "A tailored professional summary was not provided."
    )
    result.setdefault("rewritten_bullets", [])
    if not isinstance(result["rewritten_summary"], str):
        raise RuntimeError("Gemini response rewritten_summary must be a string.")
    if not isinstance(result["rewritten_bullets"], list) or not all(
        isinstance(value, str) for value in result["rewritten_bullets"]
    ):
        raise RuntimeError("Gemini response rewritten_bullets must be a list of strings.")

    return result
