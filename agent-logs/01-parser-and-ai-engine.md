# Session 01 — Core Resume Parser and Gemini Analysis Engine

## Goal

Build the core backend modules (`parser.py` and `ai_engine.py`) with strict separation of concerns, structured JSON output from Gemini, and environment-based API key handling.

## Prompt Given to Agent

Create two standalone Python modules without Streamlit UI dependencies:

1. `parser.py`: Extract text from `.pdf` (`pypdf`) and `.txt` (UTF-8 with fallback decoding) resume files, validate file types and empty/whitespace-only text, and raise clear `ValueError` messages.
2. `ai_engine.py`: Implement `analyze_resume_match(resume_text, job_description)` using `google-genai` (`from google import genai`, `from google.genai import types`), structured JSON output (`match_score`, `summary`, `missing_skills`, `strengths`, `resume_improvements`), validation of inputs and response fields, and loading `GEMINI_API_KEY` from environment variables (supporting local `.env` via `python-dotenv`).

## Agent Actions & Outcome

- Created `parser.py` with `.pdf` and `.txt` extraction, encoding fallback, and input validation.
- Created `ai_engine.py` using `google.genai` structured schema output and `os.getenv("GEMINI_API_KEY")` without hardcoded secrets.
- Verified module imports, validation errors on empty inputs, and `.env` exclusion in `.gitignore`.
