# Project Plan: AI Resume Optimizer & Job Description Matcher

## Goal
Build a locally runnable Python + Streamlit application powered by the Google Gemini API that compares a candidate's resume (PDF/TXT) against a job description, estimates match quality, highlights missing skills, and suggests targeted resume improvements.

## Schedule (Dec 1 – Dec 6)
- **Dec 1:** Repository setup (`PLAN.md`, `AGENTS.md`, `.gitignore`), environment and `.env` setup, initial `parser.py` and `ai_engine.py` skeleton.
- **Dec 2:** Complete `ai_engine.py` prompt logic, structured output parsing, and error/rate-limit handling.
- **Dec 3:** Build `app.py` in Streamlit, connect `parser.py` and `ai_engine.py`, verify local run.
- **Dec 4:** Build benchmark test pairs, `evaluation.py`, and basic unit tests.
- **Dec 5:** Export agent sessions to `agent-logs/`, write `README.md`, `DECISIONS.md`, and `REFLECTION.md`.
- **Dec 6:** Final audit (no secrets in Git, clean setup check) and tag release `v1.0`.

## Team Split
- Core application (`parser.py`, `ai_engine.py`, `app.py`), setup, and agent coding sessions.
- Test dataset, `evaluation.py`, unit tests, documentation (`README.md`, `DECISIONS.md`, `REFLECTION.md`), and backup demo video.
